"use client";

import { useState, useEffect } from "react";
import Navigation from "@/components/Navigation";
import { JournalEntry, Mood } from "@/types";
import { getJournalEntries } from "@/lib/storage";

export default function DashboardPage() {
  const [entries, setEntries] = useState<JournalEntry[]>([]);

  useEffect(() => {
    setEntries(getJournalEntries());
  }, []);

  const moodEmojis: Record<Mood, string> = {
    1: "😟",
    2: "😕",
    3: "😐",
    4: "🙂",
    5: "😊",
  };

  const avgMood = (moods: Mood[]) => {
    if (moods.length === 0) return 0;
    return moods.reduce((a, b) => a + b, 0) / moods.length;
  };

  const last7 = entries.filter((e) => {
    const d = new Date(e.date);
    const now = new Date();
    const diff = (now.getTime() - d.getTime()) / (1000 * 60 * 60 * 24);
    return diff <= 7;
  });

  const avgBefore = avgMood(entries.map((e) => e.moodBefore));
  const avgAfter = avgMood(entries.map((e) => e.moodAfter));
  const avgHorse = avgMood(entries.map((e) => e.horseMood));
  const improvement = avgAfter - avgBefore;

  const getMoodEmoji = (avg: number): string => {
    if (avg === 0) return "—";
    const rounded = Math.round(avg) as Mood;
    return moodEmojis[rounded] || "😐";
  };

  return (
    <div className="min-h-screen pb-24 bg-[#fafaf8]">
      <header className="relative bg-gradient-to-br from-stone-900 via-stone-800 to-stone-900 text-white px-6 pt-14 pb-8 overflow-hidden">
        <div className="absolute top-0 right-0 w-48 h-48 bg-gradient-to-br from-gold-400/10 to-transparent rounded-full -translate-y-1/2 translate-x-1/3" />
        <div className="relative">
          <p className="text-[10px] font-semibold text-gold-400 uppercase tracking-[0.2em] mb-2">
            Analyse
          </p>
          <h1 className="text-2xl font-bold font-[family-name:var(--font-playfair)]">
            Progression
          </h1>
          <p className="text-stone-400 text-sm mt-1">
            Vos tendances de preparation mentale
          </p>
        </div>
        <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-gold-400/50 to-transparent" />
      </header>

      <main className="px-5 py-5 max-w-lg mx-auto">
        {/* Stats overview */}
        <div className="grid grid-cols-2 gap-3 mb-8">
          <div className="bg-white rounded-2xl shadow-sm border border-stone-100 p-5 text-center">
            <p className="text-3xl font-bold text-gold-500 font-[family-name:var(--font-playfair)]">
              {entries.length}
            </p>
            <p className="text-[10px] text-stone-400 mt-1 uppercase tracking-wider font-semibold">
              Seances enregistrees
            </p>
          </div>
          <div className="bg-white rounded-2xl shadow-sm border border-stone-100 p-5 text-center">
            <p className="text-3xl font-bold text-gold-500 font-[family-name:var(--font-playfair)]">
              {last7.length}
            </p>
            <p className="text-[10px] text-stone-400 mt-1 uppercase tracking-wider font-semibold">
              Cette semaine
            </p>
          </div>
        </div>

        {entries.length > 0 ? (
          <>
            {/* Mood averages */}
            <div className="mb-8">
              <h2 className="text-lg font-bold text-stone-800 font-[family-name:var(--font-playfair)] mb-1">
                Moyennes d&apos;humeur
              </h2>
              <div className="w-8 h-0.5 bg-gold-400 mb-4 rounded-full" />

              <div className="grid grid-cols-3 gap-3">
                <div className="bg-white rounded-2xl shadow-sm border border-stone-100 p-4 text-center">
                  <p className="text-2xl mb-1">{getMoodEmoji(avgBefore)}</p>
                  <p className="text-lg font-bold text-stone-700 font-[family-name:var(--font-playfair)]">
                    {avgBefore.toFixed(1)}
                  </p>
                  <p className="text-[10px] text-stone-400 uppercase tracking-wider font-semibold mt-0.5">
                    Avant
                  </p>
                </div>
                <div className="bg-white rounded-2xl shadow-sm border border-stone-100 p-4 text-center">
                  <p className="text-2xl mb-1">{getMoodEmoji(avgAfter)}</p>
                  <p className="text-lg font-bold text-stone-700 font-[family-name:var(--font-playfair)]">
                    {avgAfter.toFixed(1)}
                  </p>
                  <p className="text-[10px] text-stone-400 uppercase tracking-wider font-semibold mt-0.5">
                    Apres
                  </p>
                </div>
                <div className="bg-white rounded-2xl shadow-sm border border-stone-100 p-4 text-center">
                  <p className="text-2xl mb-1">{getMoodEmoji(avgHorse)}</p>
                  <p className="text-lg font-bold text-stone-700 font-[family-name:var(--font-playfair)]">
                    {avgHorse.toFixed(1)}
                  </p>
                  <p className="text-[10px] text-stone-400 uppercase tracking-wider font-semibold mt-0.5">
                    Cheval
                  </p>
                </div>
              </div>
            </div>

            {/* Improvement indicator */}
            <div className="bg-white rounded-2xl shadow-sm border border-stone-100 p-6 mb-8 relative overflow-hidden">
              <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-gold-300 via-gold-400 to-gold-300" />
              <h3 className="font-semibold text-stone-800 mb-3 text-sm uppercase tracking-wider">
                Impact des seances
              </h3>
              <div className="flex items-center gap-4">
                <span
                  className={`text-3xl font-bold font-[family-name:var(--font-playfair)] ${improvement > 0 ? "text-green-600" : improvement < 0 ? "text-red-500" : "text-stone-400"}`}
                >
                  {improvement > 0 ? "+" : ""}
                  {improvement.toFixed(1)}
                </span>
                <p className="text-sm text-stone-400 leading-relaxed">
                  {improvement > 0
                    ? "Vos seances ameliorent votre humeur en moyenne !"
                    : improvement < 0
                      ? "Tendance a la baisse — pensez a varier vos exercices"
                      : "Humeur stable avant et apres les seances"}
                </p>
              </div>
            </div>

            {/* Recent entries */}
            <div>
              <h2 className="text-lg font-bold text-stone-800 font-[family-name:var(--font-playfair)] mb-1">
                Dernieres seances
              </h2>
              <div className="w-8 h-0.5 bg-gold-400 mb-4 rounded-full" />

              <div className="space-y-2">
                {entries.slice(0, 5).map((entry) => (
                  <div
                    key={entry.id}
                    className="bg-white rounded-xl shadow-sm border border-stone-100 px-5 py-3.5 flex items-center justify-between hover:shadow-md transition-shadow"
                  >
                    <span className="text-sm text-stone-500 font-medium">
                      {new Date(entry.date).toLocaleDateString("fr-FR", {
                        day: "numeric",
                        month: "short",
                      })}
                    </span>
                    <div className="flex items-center gap-2.5 text-sm">
                      <span className="text-lg">{moodEmojis[entry.moodBefore]}</span>
                      <svg className="w-4 h-4 text-gold-300" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                      </svg>
                      <span className="text-lg">{moodEmojis[entry.moodAfter]}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        ) : (
          <div className="text-center py-16 text-stone-300">
            <svg className="w-12 h-12 mx-auto mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75ZM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625ZM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z" />
            </svg>
            <p className="text-stone-400 font-medium">Pas encore de donnees</p>
            <p className="text-sm text-stone-300 mt-1">
              Commencez par enregistrer des seances dans le journal
            </p>
          </div>
        )}
      </main>

      <Navigation />
    </div>
  );
}
