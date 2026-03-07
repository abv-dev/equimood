import { JournalEntry, HorseProfile } from "@/types";

const JOURNAL_KEY = "equimood_journal";
const HORSES_KEY = "equimood_horses";

export function getJournalEntries(): JournalEntry[] {
  if (typeof window === "undefined") return [];
  const data = localStorage.getItem(JOURNAL_KEY);
  return data ? JSON.parse(data) : [];
}

export function saveJournalEntry(entry: JournalEntry): void {
  const entries = getJournalEntries();
  entries.unshift(entry);
  localStorage.setItem(JOURNAL_KEY, JSON.stringify(entries));
}

export function getHorses(): HorseProfile[] {
  if (typeof window === "undefined") return [];
  const data = localStorage.getItem(HORSES_KEY);
  return data ? JSON.parse(data) : [];
}

export function saveHorse(horse: HorseProfile): void {
  const horses = getHorses();
  const index = horses.findIndex((h) => h.id === horse.id);
  if (index >= 0) {
    horses[index] = horse;
  } else {
    horses.push(horse);
  }
  localStorage.setItem(HORSES_KEY, JSON.stringify(horses));
}

export function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2);
}
