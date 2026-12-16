#!/usr/bin/env node
// What each character knows of the World Wiki, as the engine computes it.
//   node footprint.mjs <world> [--write <dir>] [--agent id ...]
// Run from the kazusa repo. With --write, one Markdown file per character.
import path from "node:path";
import { readdirSync, mkdirSync, writeFileSync } from "node:fs";
// The Kazusa checkout: $KAZUSA, else a sibling of this world folder.
const SRC = path.join(process.env.KAZUSA ?? path.resolve(import.meta.dirname, "../../../kazusa"), "apps/kazusa/plugins/kazusa/src");
const { MemoryIndex } = await import(`${SRC}/memory/index.ts`);
const args = process.argv.slice(2);
const world = path.resolve(args[0]);
let out; const only = [];
for (let i = 1; i < args.length; i++) { if (args[i] === "--write") out = args[++i]; else if (args[i] === "--agent") only.push(args[++i]); }
const wsRoot = path.join(world, "workspaces");
const cast = readdirSync(wsRoot, { withFileTypes: true }).filter((e) => e.isDirectory() && !e.name.startsWith(".")).map((e) => e.name).sort();
const index = new MemoryIndex({ worldDir: path.join(world, "shared", "wiki"), workspaceDir: (id) => path.join(wsRoot, id) });
const w = index.world();
const kindOf = (id) => { const p = w.pages.get(id); return p.kind === "person" ? "person" : p.place ? "place" : p.group ? "group" : "lore"; };
const rows = [];
if (out) mkdirSync(out, { recursive: true });
for (const id of only.length ? only : cast) {
  if (!w.pages.has(id)) continue;
  const personal = index.personal(id);
  const fp = w.footprint(id, new Set(personal.keys()));
  const by = (depth, kind) => fp[depth].filter((p) => kindOf(p) === kind).sort();
  const own = [...personal.keys()].sort();
  const count = {}; for (const d of ["intimate", "familiar", "heard of", "none"]) for (const k of ["person", "group", "lore", "place"]) count[`${d}/${k}`] = by(d, k).length;
  rows.push({ id, intimate: fp.intimate.length, familiar: fp.familiar.length, heard: fp["heard of"].length, none: fp.none.length, own: own.length });
  if (out) {
    const sec = (title, depth, kinds) => `\n## ${title}\n` + kinds.map((k) => `- ${k} (${by(depth, k).length}): ${by(depth, k).join(", ") || "none"}`).join("\n") + "\n";
    writeFileSync(path.join(out, `${id}.md`),
      `# What ${id} knows of the World Wiki right now\n\nComputed by the engine from the groups they are in (\`in\`), each page's \`known\`, and the pages they have in their own wiki. "Knows well" = reads the whole page when it comes up; "knows" = summary and opening; "heard of" = summary only. Places are known mainly through their own place cards.\n` +
      sec("Knows well (intimate)", "intimate", ["person", "group", "lore", "place"]) +
      sec("Knows (familiar)", "familiar", ["person", "group", "lore"]) + `- place: ${by("familiar", "place").length} places\n` +
      sec("Has only heard of", "heard of", ["person", "group", "lore"]) + `- place: ${by("heard of", "place").length} places\n` +
      `\n## Does not know at all (lore and groups only)\n- group: ${by("none", "group").join(", ") || "none"}\n- lore: ${by("none", "lore").join(", ") || "none"}\n- person: ${by("none", "person").length} people\n` +
      `\n## Pages in their own wiki (${own.length})\n${own.join(", ")}\n`);
  }
}
if (!out) console.log(JSON.stringify(rows.length > 12 ? rows.slice(0, 12) : rows, null, 0));
else console.log(`wrote ${rows.length} files to ${out}`);
