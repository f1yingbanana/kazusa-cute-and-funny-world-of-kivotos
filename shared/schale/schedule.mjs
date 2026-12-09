#!/usr/bin/env node
// SCHALE Office duty. Two commands, both run from the world folder:
//
//   node shared/schale/schedule.mjs plan [--start 2026-11-21] [--days 320] [--seed 1]
//       Writes plan.json using configured shifts, roster.csv and a seed.
//       Same inputs give the same plan. Re-run only before the demo starts.
//
//   node shared/schale/schedule.mjs announce [--today 2026-11-23] [--dry-run] [--all]
//       Writes a two-line HARD_BLOCK entry into each rostered student's MEMORY.md
//       for today through the configured daysAhead horizon. Today is the
//       sim date from the Gateway's clock unless --today is given. Only
//       students who are onstage (enabled) get new shifts: a planned shift
//       from today on whose student has gone offstage is drawn again, and a
//       shift nobody can take is left empty. Idempotent: a line already there
//       is skipped, so it is safe to run often. --all plans for the whole
//       roster without asking the Gateway who is onstage.
//       Started by the world-local schale-duty plugin configured in openclaw.json.

import {
  readFileSync,
  writeFileSync,
  existsSync,
  renameSync,
  readdirSync,
} from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { parseEnv } from "node:util";
import { settings } from "./settings.mjs";
import { readNames } from "./duty.mjs";
import { rosterPage, writeRosterPage } from "./roster-page.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const WORLD = join(HERE, "..", "..");
// Gamma 1, hard cooldown 15 draws, recovery tau 15, starvation boost 0.5.
const CFG = { hardCooldown: 15, tau: 15, beta: 0.5 };

function args(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith("--")) {
      const key = argv[i].slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith("--")) out[key] = true;
      else {
        out[key] = next;
        i++;
      }
    } else out._.push(argv[i]);
  }
  return out;
}

function loadRoster(world) {
  const roster = readFileSync(join(world, "shared/schale/roster.csv"), "utf8")
    .trim()
    .split("\n")
    .slice(1)
    .map((line) => {
      const [id, ...rest] = line.split(",");
      const weight = Number(rest.pop());
      return { id, name: rest.join(","), weight };
    });
  if (
    !roster.length ||
    roster.some(
      (person) =>
        !/^[a-z0-9-]+$/.test(person.id) ||
        !Number.isFinite(person.weight) ||
        person.weight <= 0,
    ) ||
    new Set(roster.map((person) => person.id)).size !== roster.length
  ) {
    throw new Error("Roster needs distinct student ids and positive weights.");
  }
  return roster;
}

// mulberry32: a small seeded PRNG, so the plan is reproducible.
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// One shift: `assigned` keeps an earlier pick; otherwise a weighted draw from
// `roster`. With nobody to draw from, the shift is empty (null).
function draw(roster, state, random, assigned) {
  state.step += 1;
  if (!assigned && !roster.length) return null;
  const cooldown = Math.min(CFG.hardCooldown, roster.length - 1);
  const cand = [];
  let total = 0;
  for (const { id, weight } of roster) {
    const last = state.lastSeen[id];
    const dt = last === undefined ? Infinity : state.step - last;
    if (dt < cooldown) continue;
    const recency =
      dt === Infinity ? 1 : 1 - Math.exp(-(dt - cooldown) / CFG.tau);
    const starvation =
      dt === Infinity ? 1 : 1 + CFG.beta * Math.max(0, dt / (1 / weight) - 1);
    const eff = weight * recency * starvation;
    cand.push({ id, eff });
    total += eff;
  }
  let r = random() * total;
  let pick = cand.at(-1)?.id ?? null;
  for (const c of cand) {
    r -= c.eff;
    if (r <= 0) {
      pick = c.id;
      break;
    }
  }
  pick = assigned ?? pick;
  if (pick) state.lastSeen[pick] = state.step;
  return pick;
}

function addDays(iso, n) {
  const d = new Date(`${iso}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

function validDate(date) {
  if (
    typeof date !== "string" ||
    !/^\d{4}-\d{2}-\d{2}$/.test(date) ||
    new Date(`${date}T00:00:00Z`).toISOString().slice(0, 10) !== date
  ) {
    throw new Error(`Invalid simulation date: ${date}`);
  }
  return date;
}

// `active`: the students who may take a shift from today on (onstage ones);
// undefined means everyone on the roster. Days before today keep their picks.
export function extendPlan(previous, roster, options, today, active) {
  validDate(today);
  const start =
    previous?.start && previous.start < today
      ? validDate(previous.start)
      : today;
  const last =
    (previous?.days ?? [])
      .map((day) => day.date)
      .sort()
      .at(-1) ?? today;
  const until = [last, addDays(today, options.daysAhead)].sort().at(-1);
  const seed = previous?.seed ?? 1;
  if (!Number.isSafeInteger(seed))
    throw new Error("Plan seed must be an integer.");
  const random = rng(seed);
  const state = { step: 0, lastSeen: {} };
  const old = new Map((previous?.days ?? []).map((day) => [day.date, day]));
  const available = active
    ? roster.filter((person) => active.has(person.id))
    : roster;
  const days = [];
  for (let date = start; date <= until; date = addDays(date, 1)) {
    const past = date < today;
    const shifts = {};
    for (const shift of options.shifts) {
      const earlier = old.get(date)?.shifts[shift.key];
      const keep =
        earlier && (past || !active || active.has(earlier))
          ? earlier
          : undefined;
      shifts[shift.key] = draw(past ? roster : available, state, random, keep);
    }
    days.push({ date, shifts });
  }
  return {
    seed,
    start,
    shiftDefinitions: options.shifts,
    daysAhead: options.daysAhead,
    days,
  };
}

function atomicWrite(file, content) {
  const temporary = `${file}.${process.pid}.tmp`;
  writeFileSync(temporary, content, { mode: 0o600 });
  renameSync(temporary, file);
}

function readSettings(world) {
  if (process.env.SCHALE_DUTY_SETTINGS)
    return settings(JSON.parse(process.env.SCHALE_DUTY_SETTINGS));
  const config = join(world, "openclaw.json");
  return settings(
    existsSync(config)
      ? JSON.parse(readFileSync(config, "utf8")).plugins?.entries?.[
          "schale-duty"
        ]?.config
      : {},
  );
}

function plan(opts) {
  const today = validDate(opts.start ?? "2026-11-21");
  const days = Number(opts.days ?? 320);
  if (!Number.isInteger(days) || days < 1)
    throw new Error("days must be a positive integer.");
  const options = readSettings(WORLD);
  const previous = {
    seed: Number(opts.seed ?? 1),
    start: today,
    days: [{ date: addDays(today, days - 1), shifts: {} }],
  };
  const result = extendPlan(previous, loadRoster(WORLD), options, today);
  atomicWrite(
    join(WORLD, "shared/schale/plan.json"),
    JSON.stringify(result, null, 2) + "\n",
  );
  console.log(`Wrote ${result.days.length} days to plan.json`);
}

function savedEnv() {
  const envFile = join(WORLD, ".state/.env");
  return existsSync(envFile) ? parseEnv(readFileSync(envFile, "utf8")) : {};
}

// Who is onstage now, from the Gateway's character list.
async function onstage() {
  const config = JSON.parse(readFileSync(join(WORLD, "openclaw.json"), "utf8"));
  const port = config.gateway?.port ?? 18789;
  const token =
    process.env.OPENCLAW_GATEWAY_TOKEN ?? savedEnv().OPENCLAW_GATEWAY_TOKEN;
  const response = await fetch(`http://127.0.0.1:${port}/kazusa/characters`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    signal: AbortSignal.timeout(30000),
  });
  if (!response.ok)
    throw new Error(`Couldn't read who is onstage: HTTP ${response.status}`);
  const { characters } = await response.json();
  return new Set(
    characters
      .filter((character) => character.status?.onstage)
      .map((character) => character.id),
  );
}

function simToday() {
  const cli = join(WORLD, "../../../node_modules/openclaw/openclaw.mjs");
  const saved = savedEnv();
  const out = execFileSync(
    process.execPath,
    [cli, "gateway", "call", "clock.now", "--params", "{}"],
    {
      cwd: WORLD,
      env: {
        ...process.env,
        ...saved,
        OPENCLAW_CONFIG_PATH: "./openclaw.json",
        OPENCLAW_STATE_DIR: "./.state",
      },
      encoding: "utf8",
      timeout: 30000,
    },
  );
  const { simTime } = JSON.parse(out.slice(out.indexOf("{")));
  return new Date(simTime).toISOString().slice(0, 10);
}

function memoryHeading(date) {
  return `## Plans recorded for ${date}`;
}

// Match a whole bullet, including wrapped continuation lines, within one date.
// The times are the world's, which a student's own habits are not always in;
// the chat, when the world has one, is where visitors write to the desk.
export function upsertShift(text, date, shift, chat = null) {
  const heading = memoryHeading(date);
  const desk = chat ? `the SCHALE desk and in its chat, ${chat}` : "the SCHALE desk";
  const entry = `- [HARD_BLOCK] ${shift.start}-${shift.end} world time: SCHALE Office ${shift.label} shift (Arona's roster).\n  My turn at ${desk}; [[schale_student_duty|Student SCHALE Duty]] has how it goes.`;
  const sections = text.split(/(?=^## )/m);
  let at = sections.findIndex(
    (section) => section.split("\n", 1)[0].trim() === heading,
  );
  if (at < 0) {
    return `${text.trimEnd()}\n\n${heading}\n\n${entry}\n`;
  }
  const section = sections[at];
  const bullets = section.split(/(?=^- )/m);
  // Replace all older copies of this shift, regardless of line wrapping or address.
  const kept = bullets
    .filter((bullet) => {
      const flat = bullet.replace(/\s+/g, " ");
      return !(
        flat.startsWith("- [HARD_BLOCK]") &&
        flat.includes(`SCHALE Office ${shift.label} shift`) &&
        flat.includes("(Arona's roster)")
      );
    })
    .join("")
    .trimEnd();
  sections[at] =
    `${kept}${kept === heading ? "\n\n" : "\n"}${entry}\n${at + 1 < sections.length ? "\n" : ""}`;
  return sections.join("");
}

export function clearAssignments(text, dates) {
  return text
    .split(/(?=^## )/m)
    .map((section) => {
      const date = section
        .split("\n", 1)[0]
        .match(/^## Plans recorded for (\d{4}-\d{2}-\d{2})$/)?.[1];
      if (!dates.includes(date)) return section;
      return section
        .split(/(?=^- )/m)
        .filter((bullet) => {
          const flat = bullet.replace(/\s+/g, " ");
          return !(
            flat.startsWith("- [HARD_BLOCK]") &&
            flat.includes("SCHALE Office ") &&
            flat.includes(" shift (Arona's roster)")
          );
        })
        .join("");
    })
    .join("");
}

export function announce({
  today,
  dryRun = false,
  world = WORLD,
  config = readSettings(world),
  active,
}) {
  validDate(today);
  const options = settings(config);
  const file = join(world, "shared/schale/plan.json");
  const beforePlan = existsSync(file) ? readFileSync(file, "utf8") : undefined;
  const previous = beforePlan ? JSON.parse(beforePlan) : undefined;
  const planned = extendPlan(
    previous,
    loadRoster(world),
    options,
    today,
    active,
  );
  const targets = Array.from({ length: options.daysAhead + 1 }, (_, n) =>
    addDays(today, n),
  );
  const assignments = new Map();
  for (const date of targets) {
    const day = planned.days.find((entry) => entry.date === date);
    for (const shift of options.shifts) {
      const id = day.shifts[shift.key];
      if (id === null) continue;
      if (
        typeof id !== "string" ||
        !/^[a-z0-9-]+$/.test(id) ||
        !existsSync(join(world, "workspaces", id, "MEMORY.md"))
      ) {
        throw new Error(
          `Invalid or missing student for ${date} ${shift.key}: ${id}`,
        );
      }
      assignments.set(id, [...(assignments.get(id) ?? []), { date, shift }]);
    }
  }
  // Reconcile each student's managed bullets, including former assignees.
  // Check every file before writing anything, then re-read concurrent edits.
  const workspaceRoot = join(world, "workspaces");
  const memories = readdirSync(workspaceRoot, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => ({
      id: entry.name,
      path: join(workspaceRoot, entry.name, "MEMORY.md"),
    }))
    .filter((entry) => existsSync(entry.path));
  let changed = 0;
  for (const memory of memories) {
    for (let attempt = 0; attempt < 3; attempt++) {
      const before = readFileSync(memory.path, "utf8");
      let after = clearAssignments(before, targets);
      for (const { date, shift } of assignments.get(memory.id) ?? [])
        after = upsertShift(after, date, shift, options.chat);
      if (after === before) break;
      if (readFileSync(memory.path, "utf8") !== before) {
        if (attempt === 2)
          throw new Error(`MEMORY.md kept changing for ${memory.id}`);
        continue;
      }
      if (!dryRun) atomicWrite(memory.path, after);
      changed++;
      break;
    }
  }
  const serialized = JSON.stringify(planned, null, 2) + "\n";
  if (!dryRun && serialized !== beforePlan) atomicWrite(file, serialized);
  // The roster every student can look up, from the same plan.
  const roster = writeRosterPage(
    world,
    rosterPage({
      today,
      dates: targets,
      plan: planned,
      shifts: options.shifts,
      names: readNames(world),
    }),
    dryRun,
  );
  const result = {
    today,
    through: targets.at(-1),
    shifts: targets.length * options.shifts.length,
    changed,
    roster,
    dryRun,
  };
  console.log(`SCHALE: ${JSON.stringify(result)}`);
  return result;
}

if (
  process.argv[1] &&
  resolve(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  const opts = args(process.argv.slice(2));
  const [command] = opts._;
  if (command === "plan") plan(opts);
  else if (command === "announce")
    announce({
      today: opts.today ?? simToday(),
      dryRun: Boolean(opts["dry-run"]),
      active: opts.all ? undefined : await onstage(),
    });
  else
    console.error(
      "Usage: schedule.mjs plan | announce [--today YYYY-MM-DD] [--dry-run] [--all]",
    );
}
