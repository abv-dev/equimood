"use client";

import { useState } from "react";
import Navigation from "@/components/Navigation";
import AudioCard from "@/components/AudioCard";
import AudioPlayer from "@/components/AudioPlayer";
import { audioContents } from "@/lib/audio-content";
import { AudioContent } from "@/types";

type CategoryFilter = "all" | AudioContent["category"];
type TargetFilter = "all" | AudioContent["target"];

export default function ExercicesPage() {
  const [selectedAudio, setSelectedAudio] = useState<AudioContent | null>(null);
  const [categoryFilter, setCategoryFilter] = useState<CategoryFilter>("all");
  const [targetFilter, setTargetFilter] = useState<TargetFilter>("all");

  const categories: { value: CategoryFilter; label: string }[] = [
    { value: "all", label: "Tout" },
    { value: "respiration", label: "Respiration" },
    { value: "visualisation", label: "Visualisation" },
    { value: "focus", label: "Focus" },
    { value: "relaxation", label: "Relaxation" },
    { value: "preparation", label: "Preparation" },
  ];

  const targets: { value: TargetFilter; label: string }[] = [
    { value: "all", label: "Tous" },
    { value: "cavalier", label: "Cavalier" },
    { value: "cheval", label: "Cheval" },
    { value: "duo", label: "Duo" },
  ];

  const filtered = audioContents.filter((a) => {
    if (categoryFilter !== "all" && a.category !== categoryFilter) return false;
    if (targetFilter !== "all" && a.target !== targetFilter) return false;
    return true;
  });

  return (
    <div className="min-h-screen pb-24 bg-[#fafaf8]">
      <header className="relative bg-gradient-to-br from-stone-900 via-stone-800 to-stone-900 text-white px-6 pt-14 pb-8 overflow-hidden">
        <div className="absolute top-0 right-0 w-48 h-48 bg-gradient-to-br from-gold-400/10 to-transparent rounded-full -translate-y-1/2 translate-x-1/3" />
        <div className="relative">
          <p className="text-[10px] font-semibold text-gold-400 uppercase tracking-[0.2em] mb-2">
            Bibliotheque
          </p>
          <h1 className="text-2xl font-bold font-[family-name:var(--font-playfair)]">
            Seances audio
          </h1>
          <p className="text-stone-400 text-sm mt-1">
            Exercices de preparation mentale guides
          </p>
        </div>
        <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-gold-400/50 to-transparent" />
      </header>

      <main className="px-5 py-5 max-w-lg mx-auto">
        {selectedAudio && (
          <div className="mb-6">
            <AudioPlayer content={selectedAudio} />
          </div>
        )}

        {/* Category filters */}
        <div className="flex gap-2 overflow-x-auto pb-2 mb-3 -mx-1 px-1 scrollbar-hide">
          {categories.map((cat) => (
            <button
              key={cat.value}
              onClick={() => setCategoryFilter(cat.value)}
              className={`px-4 py-2 rounded-full text-xs font-semibold whitespace-nowrap transition-all duration-200 uppercase tracking-wider ${
                categoryFilter === cat.value
                  ? "bg-gradient-to-r from-gold-500 to-gold-600 text-white shadow-md shadow-gold-200"
                  : "bg-white text-stone-500 border border-stone-200 hover:border-gold-300 hover:text-gold-600"
              }`}
            >
              {cat.label}
            </button>
          ))}
        </div>

        {/* Target filters */}
        <div className="flex gap-2 mb-6">
          {targets.map((t) => (
            <button
              key={t.value}
              onClick={() => setTargetFilter(t.value)}
              className={`px-4 py-2 rounded-full text-xs font-semibold transition-all duration-200 ${
                targetFilter === t.value
                  ? "bg-stone-800 text-white"
                  : "bg-white text-stone-500 border border-stone-200 hover:border-stone-300"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Audio grid */}
        <div className="grid grid-cols-2 gap-3">
          {filtered.map((audio) => (
            <AudioCard
              key={audio.id}
              content={audio}
              onClick={setSelectedAudio}
            />
          ))}
        </div>

        {filtered.length === 0 && (
          <div className="text-center py-16 text-stone-300">
            <svg className="w-12 h-12 mx-auto mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M19.114 5.636a9 9 0 0 1 0 12.728M16.463 8.288a5.25 5.25 0 0 1 0 7.424M6.75 8.25l4.72-4.72a.75.75 0 0 1 1.28.53v15.88a.75.75 0 0 1-1.28.53l-4.72-4.72H4.51c-.88 0-1.704-.507-1.938-1.354A9.009 9.009 0 0 1 2.25 12c0-.83.112-1.633.322-2.396C2.806 8.756 3.63 8.25 4.51 8.25H6.75Z" />
            </svg>
            <p className="text-stone-400 text-sm">Aucune seance pour ces filtres</p>
          </div>
        )}
      </main>

      <Navigation />
    </div>
  );
}
