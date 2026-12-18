# SCHALE duty

This world declares its plugin in `package.json` under `kazusa.plugins`.
Setup merges its native `load.paths` and `entries` into the generated
`openclaw.json`, keeping the host plugins, slots and model settings.
For an existing world, edit `plugins.entries.schale-duty.config` in
`openclaw.json` directly; editing the template manifest only affects new setups.

```json
{
  "intervalMs": 300000,
  "startupDelayMs": 10000,
  "daysAhead": 3,
  "shifts": [
    {"key":"morning", "label":"morning", "start":"06:00", "end":"11:00"},
    {"key":"afternoon", "label":"afternoon", "start":"12:00", "end":"17:00"},
    {"key":"evening", "label":"evening", "start":"18:00", "end":"23:00"}
  ],
  "chat": "chat:group:abc123"
}
```

`intervalMs` is real time between completed announcement checks; unchanged
assignments do not rewrite memory. Each successful check logs its date range,
number of shifts and number of changed memory files. `daysAhead` is simulation
days after today: 0 writes today only, 3 writes today plus three days.
Shift times use simulation UTC, and each duty note says "world time".
`chat` is optional: a group chat that goes with the desk (one made open to
join, for visitors writing in from outside); each duty note names it. Shifts must be ordered, non-overlapping and
end later on the same day; 24:00 is allowed as an end time. Keep a shift's key
stable to retain its student assignments when changing its label or times.
Restart/reload the Gateway after plugin configuration changes.

The plugin manifest declares `activation.onStartup: true`; enabling an entry
alone does not register this service with the installed OpenClaw runtime.
The Gateway owns the service timer and cancels its child process on shutdown.
There is no separate cron job to recreate after a reset. It writes plans even
when simulation time is paused, without starting a student brain turn.
Disable the plugin to keep reset memories empty.

`roster.csv` lists student ids, names and positive selection weights. Only
students who are onstage (enabled) get shifts: each run asks the Gateway who is
onstage (`/kazusa/characters`, with the world's Gateway token). A planned shift
from today on whose student has gone offstage is drawn again from those who
are; past days keep their picks, and a shift nobody onstage can take is left
empty ("nobody" on the roster page). `announce --all` skips the check. The
announcer creates `plan.json` on first use and extends it as simulation time
advances. Existing keyed assignments are preserved. On each run it reconciles
managed duty bullets for the configured date range, including former assignees,
so changed shifts do not leave duplicate or obsolete assignments there.
Earlier days and other commitments are preserved. Reducing `daysAhead` does
not retract already announced assignments outside the new date range.
Missing students fail before memory writes. Writes replace files atomically
and check for intervening edits. Errors are logged and retried next interval.

From the world directory:

```sh
node shared/schale/schedule.mjs announce --today 2026-11-26 --dry-run
node --test shared/schale/schedule.test.mjs
```

`plan --start YYYY-MM-DD --days 320 --seed 1` deliberately replaces the plan;
use it only before a test. The regular announcer does not reroll existing days.

## The roster page

Each run also writes `shared/wiki/concepts/schale_roster.md`, "SCHALE Duty
Roster", from the same plan: who has each shift today and through `daysAhead`,
days read from today ("Today", "Tomorrow"). It is rewritten only when the day or
the roster changes. Everyone knows it (`known.everyone: knows`) and the roster
is in its opening, so students can `recall` it or have it come to mind;
`schale_student_duty` points to it.

## Discord schedule command

The plugin registers `/schedule` through OpenClaw's native `registerCommand`.
Kazusa's Discord bridge publishes public Discord commands from that registry on
connection. `/schedule` reads this world's live clock, roster and plan and
returns text; it does not start a character turn. The bot token belongs to this
world and its global command catalog is replaced on reconnect. `/link` remains
reserved for account linking. Restart the Gateway after adding or removing a
world command. No separate Discord integration is needed in this plugin.

## How students receive instructions

The procedure lives in `shared/wiki/concepts/schale_student_duty.md`, whose
`known.everyone: knows` makes its opening available to every student. Dated
memory plans refer to that concept; activity check-ins search today's plans
through the normal memory retrieval pipeline. This is relevance-based
retrieval, not a forced instruction inserted into every turn.

Duty is in person: the rostered student goes to the SCHALE Office for the
shift and works there. The template has no duty chat; a world that sets
`chat` gets it named in each duty note, and the wiki pages never mention it.

The general character skills contain no SCHALE-specific rules, and Perception
has no duty-specific attention override.
