"use client";

import { Mood } from "@/types";

interface MoodSelectorProps {
  value: Mood;
  onChange: (mood: Mood) => void;
  label: string;
}

const moodConfig: Record<Mood, { emoji: string; label: string; color: string }> = {
  1: { emoji: "😟", label: "Tres mal", color: "bg-red-50 ring-red-300" },
  2: { emoji: "😕", label: "Pas bien", color: "bg-orange-50 ring-orange-300" },
  3: { emoji: "😐", label: "Neutre", color: "bg-stone-50 ring-stone-300" },
  4: { emoji: "🙂", label: "Bien", color: "bg-gold-50 ring-gold-300" },
  5: { emoji: "😊", label: "Tres bien", color: "bg-gold-100 ring-gold-400" },
};

export default function MoodSelector({ value, onChange, label }: MoodSelectorProps) {
  return (
    <div>
      <label className="block text-sm font-medium text-stone-600 mb-3">
        {label}
      </label>
      <div className="flex gap-2">
        {([1, 2, 3, 4, 5] as Mood[]).map((mood) => {
          const config = moodConfig[mood];
          return (
            <button
              key={mood}
              type="button"
              onClick={() => onChange(mood)}
              className={`flex flex-col items-center p-2.5 rounded-xl transition-all duration-200 ${
                value === mood
                  ? `${config.color} ring-2 scale-110 shadow-sm`
                  : "bg-white hover:bg-stone-50 border border-stone-100"
              }`}
            >
              <span className="text-2xl">{config.emoji}</span>
              <span className="text-[10px] text-stone-500 mt-1 font-medium">
                {config.label}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
