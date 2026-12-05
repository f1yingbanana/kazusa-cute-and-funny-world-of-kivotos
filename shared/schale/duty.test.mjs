import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { formatSchedule, shiftAt } from "./duty.mjs";

const plan = {
  days: ["2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26"].map(
    (date, i) => ({
      date,
      shifts: { morning: `m${i}`, afternoon: `a${i}`, evening: `e${i}` },
    }),
  ),
};
const names = new Map([
  ["m0", "Kei Tendou"],
  ["a0", "Hoshino Takanashi"],
  ["e0", "Aru Rikuhachima"],
  ["m1", "Hina Sorasaki"],
  ["a1", "Kazusa Kyouyama"],
  ["e1", "Rio Tsukatsuki"],
]);
const at = (iso) => Date.parse(iso);

describe("duty shifts", () => {
  it("keeps 06-11, 12-17 and 18-23, with gaps between", () => {
    assert.equal(shiftAt(6)?.key, "morning");
    assert.equal(shiftAt(11), undefined);
    assert.equal(shiftAt(12)?.key, "afternoon");
    assert.equal(shiftAt(18)?.key, "evening");
    assert.equal(shiftAt(3), undefined);
  });
});

describe("formatSchedule", () => {
  it("uses configured shift names, minute boundaries and announcement horizon", () => {
    const text = formatSchedule({
      simMs: at("2026-11-23T08:45:00Z"),
      speed: 1,
      realMs: 0,
      plan: {
        ...plan,
        daysAhead: 0,
        shiftDefinitions: [
          {
            key: "morning",
            label: "Office hours",
            start: "08:30",
            end: "10:15",
          },
        ],
      },
      names,
    });
    assert.ok(
      text.includes("On duty now (office hours, 8:30–10:15):** Kei Tendou"),
    );
    assert.ok(!text.includes("Tue 24 Nov"));
    assert.ok(!text.includes("Afternoon"));
  });
  it("shows the sim time, speed, who is on now, the next three days and real time", () => {
    const text = formatSchedule({
      simMs: at("2026-11-23T08:30:00Z"),
      speed: 5,
      realMs: at("2026-11-26T12:00:00Z"),
      plan,
      names,
    });
    assert.ok(
      text.includes("Simulation time:** Mon 23 Nov 2026, 08:30 UTC (5x)"),
    );
    assert.ok(text.includes("On duty now (morning, 6:00–11:00):** Kei Tendou"));
    assert.ok(text.includes("Tue 24 Nov 2026"));
    assert.ok(text.includes("Morning 6:00–11:00: Hina Sorasaki"));
    assert.ok(text.includes("Real time:** 2026-11-26 12:00 UTC"));
  });

  it("says nobody is on between shifts, and when paused", () => {
    const text = formatSchedule({
      simMs: at("2026-11-23T11:30:00Z"),
      speed: 0,
      realMs: 0,
      plan,
      names,
    });
    assert.ok(text.includes("(paused)"));
    assert.ok(text.includes("On duty now:** nobody (between shifts)"));
  });

  it("says the plan isn't written yet without one", () => {
    const text = formatSchedule({
      simMs: 0,
      speed: 1,
      realMs: 0,
      plan: undefined,
      names,
    });
    assert.ok(text.includes("The duty plan isn't written yet."));
  });
});
