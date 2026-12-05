import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { registerDutyCommand } from "./commands.mjs";

test("registers a public native Discord command and reads this world's clock and plan", async () => {
  const world = mkdtempSync(join(tmpdir(), "schale-command-"));
  try {
    mkdirSync(join(world, "shared/schale"), { recursive: true });
    writeFileSync(
      join(world, "shared/schale/roster.csv"),
      "id,name,weight\nmiyo,Miyo,1\n",
    );
    writeFileSync(
      join(world, "shared/schale/plan.json"),
      JSON.stringify({
        daysAhead: 0,
        shiftDefinitions: [
          { key: "early", label: "Office hours", start: "08:30", end: "10:15" },
        ],
        days: [{ date: "2026-11-23", shifts: { early: "miyo" } }],
      }),
    );
    let command;
    registerDutyCommand(
      {
        registerCommand: (value) => {
          command = value;
        },
      },
      async (executable, args, options) => {
        assert.equal(executable, process.execPath);
        assert.deepEqual(args.slice(1), [
          "gateway",
          "call",
          "clock.now",
          "--params",
          "{}",
        ]);
        assert.equal(options.cwd, world);
        assert.equal(options.env.OPENCLAW_CONFIG_PATH, "./openclaw.json");
        return {
          stdout: JSON.stringify({
            simTime: Date.parse("2026-11-23T09:00:00Z"),
            speed: 5,
          }),
        };
      },
      world,
    );
    assert.equal(command.name, "schedule");
    assert.equal(command.requireAuth, false);
    assert.deepEqual(command.channels, ["discord"]);
    const { text } = await command.handler();
    assert.match(text, /office hours, 8:30–10:15\):\*\* Miyo/);
    assert.match(text, /\(5x\)/);
  } finally {
    rmSync(world, { recursive: true, force: true });
  }
});
