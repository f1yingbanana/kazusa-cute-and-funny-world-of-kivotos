export const DEFAULT_SHIFTS = [
  { key: "morning", label: "morning", start: "06:00", end: "11:00" },
  { key: "afternoon", label: "afternoon", start: "12:00", end: "17:00" },
  { key: "evening", label: "evening", start: "18:00", end: "23:00" },
];

export function minutes(value) {
  if (
    typeof value !== "string" ||
    !/^(?:[01]\d|2[0-3]):[0-5]\d$|^24:00$/.test(value)
  ) {
    throw new Error(
      `Invalid shift time: ${value}; use HH:mm in simulation UTC.`,
    );
  }
  const [hours, mins] = value.split(":").map(Number);
  return hours * 60 + mins;
}

export function settings(input = {}) {
  const result = {
    intervalMs: input.intervalMs ?? 300000,
    startupDelayMs: input.startupDelayMs ?? 10000,
    daysAhead: input.daysAhead ?? 3,
    shifts: input.shifts ?? DEFAULT_SHIFTS,
    chat: input.chat ?? null,
  };
  if (
    result.chat !== null &&
    (typeof result.chat !== "string" ||
      !/^chat:group:[a-z0-9][a-z0-9_-]*$/.test(result.chat))
  )
    throw new Error(
      "chat must be a group chat's address, like chat:group:abc123.",
    );
  for (const [key, min, max] of [
    ["intervalMs", 1000, 86400000],
    ["startupDelayMs", 0, 86400000],
    ["daysAhead", 0, 30],
  ]) {
    if (
      !Number.isInteger(result[key]) ||
      result[key] < min ||
      result[key] > max
    ) {
      throw new Error(`${key} must be an integer between ${min} and ${max}.`);
    }
  }
  if (
    !Array.isArray(result.shifts) ||
    !result.shifts.length ||
    result.shifts.length > 24
  ) {
    throw new Error("Configure between 1 and 24 shifts.");
  }
  const keys = new Set();
  let end = 0;
  for (const shift of result.shifts) {
    if (
      !shift ||
      typeof shift.key !== "string" ||
      !/^[a-z][a-z0-9_-]*$/.test(shift.key) ||
      keys.has(shift.key)
    ) {
      throw new Error("Shift keys must be unique lowercase identifiers.");
    }
    if (
      typeof shift.label !== "string" ||
      !shift.label.trim() ||
      /[\r\n]/.test(shift.label) ||
      shift.label.length > 80
    ) {
      throw new Error("Each shift needs a short, single-line label.");
    }
    const start = minutes(shift.start);
    const until = minutes(shift.end);
    if (start < end || start >= until)
      throw new Error(
        "Shifts must be ordered, non-overlapping and end later on the same day.",
      );
    end = until;
    keys.add(shift.key);
  }
  return result;
}
