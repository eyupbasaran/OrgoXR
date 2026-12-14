// The attempt log (FR-X06): every checked answer, hint and shown answer, kept on the device in the
// browser's local storage and nowhere else. It holds no personal data: no name, account or device id, only
// what was asked and how it went, so tolerances can be tuned afterwards (exercise catalog §5).

const STORE = 'orgoxr.attempts';
const KEEP = 1000; // entries; the oldest go first

export interface Entry {
  at: string; // ISO time
  lesson: string;
  exercise: string; // EX-…
  step: string;
  event: 'check' | 'hint' | 'shown';
  attempt: number;
  passed: boolean | null;
  measured: number | null; // the validator's value, e.g. an angle
  hints: number;
  seconds: number; // since the task began
}

export function record(entry: Omit<Entry, 'at'>, storage: Storage | undefined = globalThis.localStorage): void {
  if (!storage) return;
  try {
    const entries = read(storage);
    entries.push({ at: new Date().toISOString(), ...entry });
    storage.setItem(STORE, JSON.stringify(entries.slice(-KEEP)));
  } catch {
    // storage full or blocked (a private window): the exercise works the same without a log
  }
}

export function read(storage: Storage | undefined = globalThis.localStorage): Entry[] {
  try {
    const raw = storage?.getItem(STORE);
    return raw ? (JSON.parse(raw) as Entry[]) : [];
  } catch {
    return [];
  }
}
