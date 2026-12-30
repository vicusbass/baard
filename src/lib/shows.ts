const DAY_MS = 86_400_000;
const HOUR_MS = 3_600_000;

const dayFormat = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric',
  month: 'short',
  timeZone: 'UTC',
});
const weekdayFormat = new Intl.DateTimeFormat('en-GB', { weekday: 'long', timeZone: 'UTC' });

/** Parses a YYYY-MM-DD calendar date, throwing on typos so a bad show fails the build. */
export function parseShowDate(date: string): number {
  const time = Date.parse(`${date}T00:00:00Z`);
  // The round trip also rejects dates that would roll over, such as 2026-02-30.
  if (Number.isNaN(time) || new Date(time).toISOString().slice(0, 10) !== date) {
    throw new Error(`Invalid show date "${date}": expected a real date as YYYY-MM-DD`);
  }
  return time;
}

/** A show stays upcoming until its calendar day has ended in every timezone (UTC-12 is last). */
export function isPast(date: string, now: number): boolean {
  return now >= parseShowDate(date) + DAY_MS + 12 * HOUR_MS;
}

export function formatShowDay(date: string): string {
  return dayFormat.format(parseShowDate(date)).replace('Sept', 'Sep');
}

export function formatShowWeekday(date: string): string {
  return weekdayFormat.format(parseShowDate(date));
}

/** Groups shows by year, keeping the order they arrive in. */
export function groupByYear<T extends { date: string }>(shows: T[]): [string, T[]][] {
  const years = new Map<string, T[]>();
  for (const show of shows) {
    const year = show.date.slice(0, 4);
    years.set(year, [...(years.get(year) ?? []), show]);
  }
  return [...years];
}
