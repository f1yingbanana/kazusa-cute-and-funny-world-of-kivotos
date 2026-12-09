import assert from "node:assert/strict";
import { test } from "node:test";
import { upsertShift, announce } from "./schedule.mjs";
import { dutyService } from "./index.mjs";
import { settings } from "./settings.mjs";
import {
  mkdtempSync,
  mkdirSync,
  writeFileSync,
  readFileSync,
  rmSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const shift = { start: "06:00", end: "11:00", label: "morning" };
test("migrates wrapped duplicate plans without touching other commitments", () => {
  const old = `# Memory

## Plans recorded for 2026-11-26

- [HARD_BLOCK] 06:00-11:00 SCHALE Office morning shift (Arona's roster). Be at
  SCHALE Office and in chat:group:uhrxf7wbdi then.
- [HARD_BLOCK] 06:00-11:00 SCHALE Office morning shift (Arona's roster). Be at SCHALE Office and in chat:group:uhrxf7wbdi then.
- Lunch with a friend.

## Plans recorded for 2026-11-27

- Keep this.
`;
  const next = upsertShift(old, "2026-11-26", shift);
  assert.equal((next.match(/\[HARD_BLOCK\]/g) ?? []).length, 1);
  assert.ok(!next.includes("chat:"));
  assert.ok(
    next.includes(
      "06:00-11:00 world time: SCHALE Office morning shift (Arona's roster).\n  My turn at the SCHALE desk; [[schale_student_duty|Student SCHALE Duty]] has how it goes.",
    ),
  );
  assert.ok(next.includes("- Lunch with a friend."));
  assert.ok(
    next.endsWith("## Plans recorded for 2026-11-27\n\n- Keep this.\n"),
  );
  assert.equal(upsertShift(next, "2026-11-26", shift), next);
});

test("names the desk's chat when the world has one, and moves a plan to it", () => {
  const plain = upsertShift("# Memory\n", "2026-11-26", shift);
  const next = upsertShift(plain, "2026-11-26", shift, "chat:group:office1");
  assert.equal((next.match(/\[HARD_BLOCK\]/g) ?? []).length, 1);
  assert.ok(
    next.includes(
      "My turn at the SCHALE desk and in its chat, chat:group:office1; [[schale_student_duty",
    ),
  );
  assert.equal(
    upsertShift(next, "2026-11-26", shift, "chat:group:office1"),
    next,
  );
  assert.throws(() => settings({ chat: "group:office1" }));
  assert.equal(settings({ chat: "chat:group:office1" }).chat, "chat:group:office1");
});

test("new two-line plans stay byte-identical on subsequent runs", () => {
  const next = upsertShift("# Memory\n", "2026-11-26", shift);
  assert.equal(upsertShift(next, "2026-11-26", shift), next);
});

test("service schedules recurring work owned by the Gateway lifetime", async () => {
  let job;
  let calls = 0;
  const controller = new AbortController();
  dutyService(
    { intervalMs: 12345, startupDelayMs: 23 },
    async (_node, args, options) => {
      calls++;
      assert.equal(args.at(-1), "announce");
      assert.equal(options.signal, controller.signal);
      assert.equal(
        JSON.parse(options.env.SCHALE_DUTY_SETTINGS).intervalMs,
        12345,
      );
      assert.equal(args[0], "/world/shared/schale/schedule.mjs");
    },
    "/world",
  ).start({
    scheduler: {
      signal: controller.signal,
      schedule: (value) => {
        job = value;
      },
    },
    logger: { warn: () => assert.fail("Unexpected failure") },
  });
  assert.equal(job.delayMs, 23);
  assert.equal(job.everyMs, 12345);
  await job.run();
  await job.run();
  assert.equal(calls, 2);
});

test("rejects overlapping shifts and invalid lookahead", () => {
  assert.throws(() => settings({ daysAhead: -1 }));
  assert.throws(() =>
    settings({
      shifts: [
        shift,
        { key: "other", label: "other", start: "10:00", end: "12:00" },
      ],
    }),
  );
  assert.throws(() => settings({ shifts: [{ ...shift, end: "25:00" }] }));
});

test("creates and extends a plan, reconciles changed shifts, and writes only the configured horizon", () => {
  const world = mkdtempSync(join(tmpdir(), "schale-duty-"));
  try {
    mkdirSync(join(world, "shared/schale"), { recursive: true });
    writeFileSync(
      join(world, "shared/schale/roster.csv"),
      "id,name,weight\na,A,1\nb,B,1\n",
    );
    for (const id of ["a", "b"]) {
      mkdirSync(join(world, "workspaces", id), { recursive: true });
      writeFileSync(join(world, "workspaces", id, "MEMORY.md"), "# Memory\n");
    }
    const config = {
      daysAhead: 1,
      shifts: [
        { key: "morning", label: "early", start: "08:15", end: "10:45" },
      ],
    };
    const today = "2026-11-26";
    announce({ world, today, config, dryRun: true });
    assert.equal(
      readFileSync(join(world, "workspaces/a/MEMORY.md"), "utf8"),
      "# Memory\n",
    );
    announce({ world, today, config });
    const planFile = join(world, "shared/schale/plan.json");
    const before = readFileSync(planFile, "utf8");
    const plan = JSON.parse(before);
    assert.equal(plan.days.length, 2);
    const first = plan.days[0].shifts.morning;
    const file = join(world, "workspaces", first, "MEMORY.md");
    assert.ok(readFileSync(file, "utf8").includes("08:15-10:45"));
    assert.equal(announce({ world, today, config }).changed, 0);
    assert.equal(readFileSync(planFile, "utf8"), before);
    const moved = {
      ...config,
      shifts: [
        { key: "morning", label: "early", start: "09:00", end: "11:30" },
      ],
    };
    announce({ world, today, config: moved });
    const memory = readFileSync(file, "utf8");
    assert.ok(!memory.includes("08:15-10:45"));
    assert.ok(memory.includes("09:00-11:30"));
    assert.equal(
      JSON.parse(readFileSync(planFile, "utf8")).days[0].shifts.morning,
      first,
    );
    announce({ world, today: "2026-11-28", config: moved });
    assert.equal(
      JSON.parse(readFileSync(planFile, "utf8")).days.at(-1).date,
      "2026-11-29",
    );
  } finally {
    rmSync(world, { recursive: true, force: true });
  }
});

function dutyWorld(ids) {
  const world = mkdtempSync(join(tmpdir(), "schale-duty-"));
  mkdirSync(join(world, "shared/schale"), { recursive: true });
  writeFileSync(
    join(world, "shared/schale/roster.csv"),
    `id,name,weight\n${ids.map((id) => `${id},${id.toUpperCase()},1`).join("\n")}\n`,
  );
  for (const id of ids) {
    mkdirSync(join(world, "workspaces", id), { recursive: true });
    writeFileSync(join(world, "workspaces", id, "MEMORY.md"), "# Memory\n");
  }
  return world;
}
const oneShift = {
  daysAhead: 2,
  shifts: [{ key: "morning", label: "morning", start: "06:00", end: "11:00" }],
};
const planOf = (world) =>
  JSON.parse(readFileSync(join(world, "shared/schale/plan.json"), "utf8"));
const picks = (world) => planOf(world).days.map((day) => day.shifts.morning);

test("only onstage students get shifts", () => {
  const world = dutyWorld(["a", "b", "c"]);
  try {
    announce({
      world,
      today: "2026-11-26",
      config: oneShift,
      active: new Set(["b"]),
    });
    assert.deepEqual(picks(world), ["b", "b", "b"]);
    for (const id of ["a", "c"])
      assert.equal(
        readFileSync(join(world, "workspaces", id, "MEMORY.md"), "utf8"),
        "# Memory\n",
      );
  } finally {
    rmSync(world, { recursive: true, force: true });
  }
});

test("a student who goes offstage loses shifts from today on, not past ones", () => {
  const world = dutyWorld(["a", "b"]);
  try {
    announce({
      world,
      today: "2026-11-26",
      config: oneShift,
      active: new Set(["a"]),
    });
    assert.deepEqual(picks(world), ["a", "a", "a"]);
    announce({
      world,
      today: "2026-11-27",
      config: oneShift,
      active: new Set(["b"]),
    });
    assert.deepEqual(picks(world), ["a", "b", "b", "b"]);
    const memory = readFileSync(join(world, "workspaces/a/MEMORY.md"), "utf8");
    const day = (date) =>
      memory.split(/(?=^## )/m).find((section) => section.includes(date)) ?? "";
    assert.ok(day("2026-11-26").includes("[HARD_BLOCK]"));
    assert.ok(!day("2026-11-27").includes("[HARD_BLOCK]"));
  } finally {
    rmSync(world, { recursive: true, force: true });
  }
});

test("a shift nobody onstage can take stays empty", () => {
  const world = dutyWorld(["a"]);
  try {
    const result = announce({
      world,
      today: "2026-11-26",
      config: oneShift,
      active: new Set(),
    });
    assert.deepEqual(picks(world), [null, null, null]);
    assert.equal(result.changed, 0);
    assert.ok(
      readFileSync(
        join(world, "shared/wiki/concepts/schale_roster.md"),
        "utf8",
      ).includes("nobody"),
    );
  } finally {
    rmSync(world, { recursive: true, force: true });
  }
});
