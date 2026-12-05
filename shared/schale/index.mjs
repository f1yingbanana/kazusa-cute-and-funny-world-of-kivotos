import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { join } from "node:path";
import { registerDutyCommand } from "./commands.mjs";
import { settings } from "./settings.mjs";

const execute = promisify(execFile);

export function dutyService(config = {}, run = execute, world = process.cwd()) {
  const options = settings(config);
  return {
    id: "schale-duty",
    apiVersion: 2,
    start({ scheduler, logger }) {
      scheduler.schedule({
        id: "announce",
        delayMs: options.startupDelayMs,
        everyMs: options.intervalMs,
        async run() {
          try {
            const result = await run(
              process.execPath,
              [join(world, "shared/schale/schedule.mjs"), "announce"],
              {
                cwd: world,
                env: {
                  ...process.env,
                  SCHALE_DUTY_SETTINGS: JSON.stringify(options),
                },
                signal: scheduler.signal,
                timeout: 60000,
                maxBuffer: 1024 * 1024,
              },
            );
            if (result?.stdout?.trim()) logger.info(result.stdout.trim());
          } catch (error) {
            if (!scheduler.signal.aborted)
              logger.warn(`SCHALE announcement failed: ${error.message}`);
          }
        },
      });
    },
  };
}

export default {
  id: "schale-duty",
  register(api) {
    api.registerService(dutyService(api.pluginConfig));
    registerDutyCommand(api);
  },
};
