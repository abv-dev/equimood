export type Mood = 1 | 2 | 3 | 4 | 5;

export interface AudioContent {
  id: string;
  title: string;
  description: string;
  category: "respiration" | "visualisation" | "focus" | "relaxation" | "preparation";
  duration: number; // in seconds
  audioUrl: string;
  coverImage?: string;
  tags: string[];
  target: "cavalier" | "cheval" | "duo";
}

export interface JournalEntry {
  id: string;
  date: string;
  moodBefore: Mood;
  moodAfter: Mood;
  horseName: string;
  horseMood: Mood;
  notes: string;
  audioListened: string[]; // IDs of audio content listened
  createdAt: string;
}

export interface Exercise {
  id: string;
  title: string;
  description: string;
  category: "respiration" | "visualisation" | "focus" | "relaxation";
  duration: number; // in minutes
  steps: string[];
}

export interface HorseProfile {
  id: string;
  name: string;
  observations: HorseObservation[];
}

export interface HorseObservation {
  id: string;
  date: string;
  horseId: string;
  mood: Mood;
  behavior: string[];
  notes: string;
}
