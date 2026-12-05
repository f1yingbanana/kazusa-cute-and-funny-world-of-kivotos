import { test } from "node:test";
import assert from "node:assert/strict";
import { rosterPage } from "./roster-page.mjs";

const shifts = [
  { key: "morning", label: "morning", start: "06:00", end: "11:00" },
  { key: "evening", label: "evening", start: "18:00", end: "23:00" },
];
const plan = {
  days: [
    { date: "2026-11-21", shifts: { morning: "juri-ushimaki", evening: "azusa-shirasu" } },
    { date: "2026-11-22", shifts: { morning: "chiaki-motomiya" } },
  ],
};
const names = new Map([
  ["juri-ushimaki", "Juri Ushimaki"],
  ["azusa-shirasu", "Azusa Shirasu"],
  ["chiaki-motomiya", "Chiaki Motomiya"],
]);

test("lists each day's shifts in the opening, everyone knowing it, days read from today", () => {
  const page = rosterPage({
    today: "2026-11-21",
    dates: ["2026-11-21", "2026-11-22", "2026-11-23"],
    plan,
    shifts,
    names,
  });
  assert.match(page, /known:\n  everyone: knows/);
  // No `##` sections: those reach only who knows a page closely.
  assert.doesNotMatch(page, /^## /m);
  assert.match(
    page,
    /Today, Sat 21 Nov 2026: morning \(06:00–11:00\) \[\[juri-ushimaki\|Juri Ushimaki\]\]; evening \(18:00–23:00\) \[\[azusa-shirasu\|Azusa Shirasu\]\]\./,
  );
  assert.match(page, /Tomorrow, Sun 22 Nov 2026: morning \(06:00–11:00\) \[\[chiaki-motomiya\|Chiaki Motomiya\]\]; evening \(18:00–23:00\) nobody\./);
  assert.match(page, /\nMon 23 Nov 2026: morning \(06:00–11:00\) nobody/);
});
