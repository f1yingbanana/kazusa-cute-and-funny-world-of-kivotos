// The SCHALE Duty Roster as a world wiki page every student knows, written by
// the announcer from the plan: who has each shift today and the next days.
// Students look it up (or have it come to mind) instead of trusting a habit.
import {
  existsSync,
  mkdirSync,
  readFileSync,
  renameSync,
  writeFileSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { dayLabel } from "./duty.mjs";

export const ROSTER_PAGE = "shared/wiki/concepts/schale_roster.md";

function addDays(date, days) {
  const at = new Date(`${date}T00:00:00Z`);
  at.setUTCDate(at.getUTCDate() + days);
  return at.toISOString().slice(0, 10);
}

/**
 * The page for `today` and the days after it in `dates`. The roster sits in
 * the page's opening, which everyone who knows the page reads; sections would
 * reach only those who know it closely. Days read from today ("Today",
 * "Tomorrow"), since the page is rewritten when the day changes.
 */
export function rosterPage({ today, dates, plan, shifts, names }) {
  const name = (id) => (id ? `[[${id}|${names.get(id) ?? id}]]` : "nobody");
  const days = dates.map((date) => {
    const day = plan.days.find((entry) => entry.date === date);
    const when =
      date === today
        ? `Today, ${dayLabel(date)}`
        : date === addDays(today, 1)
          ? `Tomorrow, ${dayLabel(date)}`
          : dayLabel(date);
    const list = shifts
      .map(
        (shift) =>
          `${shift.label.toLowerCase()} (${shift.start}–${shift.end}) ${name(day?.shifts[shift.key])}`,
      )
      .join("; ");
    return `${when}: ${list}.`;
  });
  return [
    "---",
    "name: SCHALE Duty Roster",
    "aliases:",
    "  - Arona's roster",
    "  - SCHALE roster",
    "  - duty roster",
    "summary: Who has each SCHALE Office shift today and the next days, as Arona keeps it.",
    "known:",
    "  everyone: knows",
    "---",
    "",
    "# SCHALE Duty Roster",
    "",
    "Arona's dated roster for [[schale_student_duty|Student SCHALE Duty]]. The student named for a shift is the one on duty then, and nobody else is.",
    "",
    ...days.flatMap((line) => [line, ""]),
  ].join("\n");
}

/** Writes the page if it changed; returns whether it did. */
export function writeRosterPage(world, page, dryRun = false) {
  const file = join(world, ROSTER_PAGE);
  const before = existsSync(file) ? readFileSync(file, "utf8") : undefined;
  if (before === page) return false;
  if (!dryRun) {
    mkdirSync(dirname(file), { recursive: true });
    const temporary = `${file}.${process.pid}.tmp`;
    writeFileSync(temporary, page);
    renameSync(temporary, file);
  }
  return true;
}
