// SCHALE Office duty, read from the world's plan (shared/schale/plan.json),
// written by shared/schale/schedule.mjs. Everything here is in simulation time
// (UTC), the same clock the characters live by.
import { readFileSync } from "node:fs";
import { join } from "node:path";
export const SHIFTS = [
  { key: "morning", label: "Morning", start: 6, end: 11 },
  { key: "afternoon", label: "Afternoon", start: 12, end: 17 },
  { key: "evening", label: "Evening", start: 18, end: 23 },
];
/** The rostered students' names by id, from shared/schale/roster.csv. */
export function readNames(world) {
  const names = new Map();
  const lines = readFileSync(
    join(world, "shared", "schale", "roster.csv"),
    "utf8",
  )
    .trim()
    .split("\n")
    .slice(1);
  for (const line of lines) {
    const [id, ...rest] = line.split(",");
    rest.pop();
    names.set(id, rest.join(","));
  }
  return names;
}
/** The plan, or undefined before schedule.mjs has written one. */
export function readPlan(world) {
  try {
    return JSON.parse(
      readFileSync(join(world, "shared", "schale", "plan.json"), "utf8"),
    );
  } catch {
    return undefined;
  }
}
/** The sim time as YYYY-MM-DD and hours into the day, in UTC. */
export function splitSimTime(simMs) {
  const at = new Date(simMs);
  return {
    date: at.toISOString().slice(0, 10),
    hour: at.getUTCHours(),
    minute: at.getUTCMinutes(),
  };
}
/** The shift running at this sim time, if any. */
export function shiftAt(hour, shifts = SHIFTS) {
  return shifts.find((shift) => hour >= shift.start && hour < shift.end);
}
const hours = (time) => {
  const [hour, minute] = time.split(":").map(Number);
  return hour + minute / 60;
};
const shiftTime = (hour) =>
  `${Math.floor(hour)}:${String(Math.round((hour % 1) * 60)).padStart(2, "0")}`;
const WEEKDAY = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const MONTH = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];
/** Mon 23 Nov 2026, from YYYY-MM-DD. */
export function dayLabel(date) {
  const at = new Date(`${date}T00:00:00Z`);
  return `${WEEKDAY[at.getUTCDay()]} ${at.getUTCDate()} ${MONTH[at.getUTCMonth()]} ${at.getUTCFullYear()}`;
}
function hhmm(hour, minute) {
  return `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}`;
}
function addDays(date, days) {
  const at = new Date(`${date}T00:00:00Z`);
  at.setUTCDate(at.getUTCDate() + days);
  return at.toISOString().slice(0, 10);
}
/**
 * The schedule as the Discord command shows it: the simulation's time and
 * speed, who is on duty now, the next three days, and the real time.
 */
export function formatSchedule({ simMs, speed, realMs, plan, names }) {
  const { date, hour, minute } = splitSimTime(simMs);
  const name = (id) => (id && names.get(id)) || id || "nobody";
  const pace = speed === 0 ? "paused" : `${speed}x`;
  const lines = [
    `**Simulation time:** ${dayLabel(date)}, ${hhmm(hour, minute)} UTC (${pace})`,
  ];
  if (!plan) {
    lines.push("", "The duty plan isn't written yet.");
  } else {
    const shifts =
      plan.shiftDefinitions?.map((shift) => ({
        ...shift,
        start: hours(shift.start),
        end: hours(shift.end),
      })) ?? SHIFTS;
    const daysAhead = plan.daysAhead ?? 3;
    const clockHour = hour + minute / 60;
    const today = plan.days.find((day) => day.date === date);
    const now = shiftAt(clockHour, shifts);
    lines.push(
      "",
      now && today
        ? `**On duty now (${now.label.toLowerCase()}, ${shiftTime(now.start)}–${shiftTime(now.end)}):** ${name(today.shifts[now.key])}`
        : "**On duty now:** nobody (between shifts)",
    );
    // The next shift that hasn't started yet, which can be today's.
    const upcoming = Array.from({ length: daysAhead + 1 }, (_, n) => n).flatMap(
      (ahead) => {
        const target = addDays(date, ahead);
        const day = plan.days.find((entry) => entry.date === target);
        return shifts
          .filter((shift) => ahead > 0 || shift.start > clockHour)
          .map((shift) => ({ target, shift, id: day?.shifts[shift.key] }));
      },
    );
    const next = upcoming[0];
    if (next)
      lines.push(
        "",
        `**Next shift:** ${next.target === date ? "today" : dayLabel(next.target)}, ${next.shift.label.toLowerCase()} ${shiftTime(next.shift.start)}–${shiftTime(next.shift.end)}: ${next.id ? name(next.id) : "not planned"}`,
      );
    for (let ahead = 0; ahead <= daysAhead; ahead++) {
      const target = addDays(date, ahead);
      const day = plan.days.find((entry) => entry.date === target);
      lines.push("", `**${ahead === 0 ? "Today" : dayLabel(target)}**`);
      for (const shift of shifts) {
        if (ahead === 0 && shift.start <= clockHour) continue;
        lines.push(
          `${shift.label[0]?.toUpperCase()}${shift.label.slice(1)} ${shiftTime(shift.start)}–${shiftTime(shift.end)}: ${day ? name(day.shifts[shift.key]) : "not planned"}`,
        );
      }
    }
  }
  const real = new Date(realMs).toISOString().replace("T", " ").slice(0, 16);
  lines.push("", `**Real time:** ${real} UTC`);
  return lines.join("\n");
}
