#!/usr/bin/env node
/**
 * Builds `shared/memory-vectors.sqlite`: the World Wiki's search vectors with
 * Kazusa's default memory search model, shipped so a new world searches its
 * wiki by meaning from the first turn instead of embedding ~8,000 passages.
 * Kazusa reads the file beneath a world's own vectors and never writes it.
 *
 * Run from the world folder. It loads Kazusa's own code to split pages into
 * passages exactly as the app does: `--kazusa <checkout>`, else `$KAZUSA`,
 * else a `kazusa` checkout beside this world's folder.
 *
 *   node --experimental-transform-types tools/vectors/vectors.mjs \
 *     [--kazusa <checkout>] [--from <memory-vectors.sqlite> ...]
 *
 * The shipped file's own vectors are reused, so a rebuild embeds only what
 * changed. `--from` adds worlds' own caches
 * (`.state/kazusa/memory-vectors.sqlite`); vectors are keyed by the passage's
 * text, so any world's work counts. Passages none of them has are embedded
 * with `EMBEDDINGS_API_KEY` (OpenAI, or `EMBEDDINGS_BASE_URL` for another
 * OpenAI-compatible host that serves text-embedding-3-small); without a key
 * they are left out and a world embeds them itself.
 *
 * `--check [--min <percent>]` writes nothing: it says how many World Wiki
 * passages the shipped file covers, and fails below `--min` (95 by default).
 * Run it before a release.
 */
import { createHash } from "node:crypto";
import { existsSync, renameSync, rmSync, statSync } from "node:fs";
import path from "node:path";
import { DatabaseSync } from "node:sqlite";

/** The vectors Kazusa's default model makes, whichever provider serves it. */
const MODEL = "openai/text-embedding-3-small";
const BATCH = 96;

const args = process.argv.slice(2);
/** Every value given after `flag`; a flag with none stops the run. */
const values = (flag) =>
  args.flatMap((arg, at) => {
    if (arg !== flag) return [];
    const value = args[at + 1];
    if (!value || value.startsWith("--")) {
      console.error(`${flag} needs a value.`);
      process.exit(2);
    }
    return [value];
  });
// Like the story tools: `--kazusa`, else `$KAZUSA`, else a checkout beside this world.
const kazusa = path.resolve(
  values("--kazusa")[0] ?? process.env.KAZUSA ?? "../kazusa",
);
const world = process.cwd();
const out = path.join(world, "shared/memory-vectors.sqlite");
const sources = [
  ...(existsSync(out) ? [out] : []),
  ...values("--from").map((file) => path.resolve(file)),
];
const check = args.includes("--check");
const min = Number(values("--min")[0] ?? 95);
if (!(min >= 0 && min <= 100)) {
  console.error("--min is a percentage, 0 to 100.");
  process.exit(2);
}

const memory = path.join(
  kazusa,
  "apps/kazusa/plugins/kazusa/src/memory/index.ts",
);
if (!existsSync(memory)) {
  console.error(`No Kazusa source at ${kazusa}: pass --kazusa <checkout>.`);
  process.exit(2);
}
const { MemoryIndex, WORLD_SCOPE } = await import(memory);

// Every World Wiki passage, as the app splits it.
const index = new MemoryIndex({
  worldDir: path.join(world, "shared/wiki"),
  workspaceDir: () => undefined,
});
index.world();
const hashOf = (text) => createHash("sha256").update(text).digest("hex");
const wanted = new Map(
  index
    .unembedded([WORLD_SCOPE], Number.POSITIVE_INFINITY)
    .map((text) => [hashOf(text), text]),
);

/** What `file` holds for the default model, valid rows only, by hash. */
const vectorsIn = (file) => {
  const db = new DatabaseSync(file, { readOnly: true });
  try {
    return new Map(
      db
        .prepare("SELECT hash, vector FROM vectors WHERE model = ?")
        .all(MODEL)
        .filter(({ vector }) => vector.byteLength === 1536 * 4)
        .map(({ hash, vector }) => [hash, new Uint8Array(vector)]),
    );
  } finally {
    db.close();
  }
};

if (check) {
  const shipped = existsSync(out) ? vectorsIn(out) : new Map();
  const covered = [...wanted.keys()].filter((hash) => shipped.has(hash));
  const percent = wanted.size ? (100 * covered.length) / wanted.size : 100;
  const unused = [...shipped.keys()].filter((hash) => !wanted.has(hash));
  console.log(
    `${path.relative(world, out)} covers ${covered.length} of ${wanted.size} World Wiki passages (${percent.toFixed(1)}%); ${unused.length} of its vectors are for passages no page has now.`,
  );
  if (percent < min) {
    console.error(
      `Below ${min}%: a new world would embed ${wanted.size - covered.length} passages itself. Rebuild before releasing (tools/README.md, "Search vectors").`,
    );
    process.exit(1);
  }
  process.exit(0);
}

const found = new Map();
for (const file of sources) {
  for (const [hash, vector] of vectorsIn(file))
    if (wanted.has(hash) && !found.has(hash)) found.set(hash, vector);
}
console.log(
  `${wanted.size} passages; ${found.size} found in ${sources.length} caches.`,
);

const missing = [...wanted].filter(([hash]) => !found.has(hash));
const key = process.env.EMBEDDINGS_API_KEY;
if (missing.length && key) {
  const base = (
    process.env.EMBEDDINGS_BASE_URL ?? "https://api.openai.com/v1"
  ).replace(/\/+$/, "");
  // OpenRouter and the like name it with its maker; OpenAI doesn't.
  const model = base.includes("api.openai.com")
    ? "text-embedding-3-small"
    : MODEL;
  for (let at = 0; at < missing.length; at += BATCH) {
    const batch = missing.slice(at, at + BATCH);
    const response = await fetch(`${base}/embeddings`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${key}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ model, input: batch.map(([, text]) => text) }),
    });
    if (!response.ok)
      throw new Error(`Embeddings failed: HTTP ${response.status}`);
    const { data } = await response.json();
    for (const { index: i, embedding } of data)
      found.set(
        batch[i][0],
        new Uint8Array(Float32Array.from(embedding).buffer),
      );
    console.log(
      `Embedded ${Math.min(at + BATCH, missing.length)} of ${missing.length}.`,
    );
  }
} else if (missing.length)
  console.log(
    `${missing.length} passages left out: set EMBEDDINGS_API_KEY to embed them.`,
  );

// Written whole, then moved into place: one table, rollback journal (opened
// read only, a WAL file would need its sidecars), rows in hash order so a
// rebuild of unchanged passages gives the same bytes. 64 KB pages hold ten
// 6 KB vectors each: 6.6 KB a passage, where 4 KB pages took 8.7 KB.
const temp = `${out}.tmp`;
rmSync(temp, { force: true });
const db = new DatabaseSync(temp);
db.exec(
  "PRAGMA page_size = 65536; PRAGMA journal_mode = DELETE; CREATE TABLE vectors (hash TEXT, model TEXT, vector BLOB, PRIMARY KEY (hash, model)) WITHOUT ROWID;",
);
const insert = db.prepare("INSERT INTO vectors VALUES (?, ?, ?)");
db.exec("BEGIN");
for (const hash of [...found.keys()].sort())
  insert.run(hash, MODEL, found.get(hash));
db.exec("COMMIT");
db.exec("VACUUM");
db.close();
renameSync(temp, out);
console.log(
  `${path.relative(world, out)}: ${found.size} of ${wanted.size} passages, ${(statSync(out).size / 1048576).toFixed(1)} MB.`,
);
