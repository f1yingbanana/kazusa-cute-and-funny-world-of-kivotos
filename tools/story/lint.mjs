#!/usr/bin/env node
// Lint a world folder offline: node lint.mjs <world> [--agent id ...] [--audit] [--all-agents]
import path from "node:path";
import { readdirSync, existsSync } from "node:fs";
// The Kazusa checkout: $KAZUSA, else a sibling of this world folder.
const SRC = path.join(process.env.KAZUSA ?? path.resolve(import.meta.dirname, "../../../kazusa"), "apps/kazusa/plugins/kazusa/src");
const { MemoryIndex } = await import(`${SRC}/memory/index.ts`);
const { lintWorld, lintPersonal } = await import(`${SRC}/memory/lint.ts`);
const { lintMap } = await import(`${SRC}/location/world.ts`);
const { auditWorld } = await import(`${SRC}/memory/audit.ts`);
const args = process.argv.slice(2);
const world = path.resolve(args[0]);
const agents = [];
let audit = false, all = false;
for (let i = 1; i < args.length; i++) {
  if (args[i] === "--agent") agents.push(args[++i]);
  else if (args[i] === "--audit") audit = true;
  else if (args[i] === "--all-agents") all = true;
}
const wsRoot = path.join(world, "workspaces");
const cast = readdirSync(wsRoot, { withFileTypes: true }).filter((e) => e.isDirectory() && !e.name.startsWith(".")).map((e) => e.name).sort();
const index = new MemoryIndex({ worldDir: path.join(world, "shared", "wiki"), workspaceDir: (id) => path.join(wsRoot, id) });
const w = index.world();
const show = (label, findings) => {
  const errs = findings.filter((f) => f.severity === "error" || f.level === "error");
  console.log(`## ${label}: ${findings.length} findings`);
  for (const f of findings) console.log("  " + JSON.stringify(f));
};
const held = new Set(cast.flatMap((id) => [...index.personal(id).keys()]));
if (!agents.length && !all) show("world", [...lintWorld(w, held), ...lintMap(path.join(world, "shared", "wiki"))]);
for (const id of all ? cast : agents) {
  const f = lintPersonal(id, index.personal(id).values(), w);
  if (f.length || !all) show(`agent ${id}`, f);
}
if (audit) console.log(JSON.stringify(auditWorld(w, cast, (id) => index.personal(id), "arona"), null, 1));
