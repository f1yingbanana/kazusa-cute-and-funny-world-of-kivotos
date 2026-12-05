import { execFile } from "node:child_process";
import { promisify, parseEnv } from "node:util";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { formatSchedule, readNames, readPlan } from "./duty.mjs";

const execute = promisify(execFile);

export function registerDutyCommand(api, run = execute, world = process.cwd()) {
  api.registerCommand({
    name: "schedule",
    description: "Show the SCHALE Office duty schedule",
    channels: ["discord"],
    requireAuth: false,
    async handler() {
      const envFile = join(world, ".state/.env");
      const saved = existsSync(envFile)
        ? parseEnv(readFileSync(envFile, "utf8"))
        : {};
      const { stdout } = await run(
        process.execPath,
        [
          join(world, "../../../node_modules/openclaw/openclaw.mjs"),
          "gateway",
          "call",
          "clock.now",
          "--params",
          "{}",
        ],
        {
          cwd: world,
          encoding: "utf8",
          timeout: 30000,
          env: {
            ...process.env,
            ...saved,
            OPENCLAW_CONFIG_PATH: "./openclaw.json",
            OPENCLAW_STATE_DIR: "./.state",
          },
        },
      );
      const { simTime, speed } = JSON.parse(stdout.slice(stdout.indexOf("{")));
      const plan = readPlan(world);
      return {
        text: formatSchedule({
          simMs: simTime,
          speed,
          realMs: Date.now(),
          plan,
          names: plan ? readNames(world) : new Map(),
        }),
      };
    },
  });
}
