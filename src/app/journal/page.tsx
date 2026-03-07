"use client";

import { useState, useEffect } from "react";
import Navigation from "@/components/Navigation";
import MoodSelector from "@/components/MoodSelector";
import { JournalEntry, Mood } from "@/types";
import { getJournalEntries, saveJournalEntry, generateId } from "@/lib/storage";

export default function JournalPage() {
  const [entries, setEntries] = useState<JournalEntry[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [moodBefore, setMoodBefore] = useState<Mood>(3);
  const [moodAfter, setMoodAfter] = useState<Mood>(3);
  const [horseName, setHorseName] = useState("");
  const [horseMood, setHorseMood] = useState<Mood>(3);
  const [notes, setNotes] = useState("");

  useEffect(() => {
    setEntries(getJournalEntries());
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const entry: JournalEntry = {
      id: generateId(),
      date: new Date().toISOString().split("T")[0],
      moodBefore,
      moodAfter,
      horseName,
      horseMood,
      notes,
      audioListened: [],
      createdAt: new Date().toISOString(),
    };
    saveJournalEntry(entry);
    setEntries(getJournalEntries());
    setShowForm(false);
    setMoodBefore(3);
    setMoodAfter(3);
    setHorseName("");
    setHorseMood(3);
    setNotes("");
  };

  const moodEmojis: Record<Mood, string> = {
    1: "😟",
    2: "😕",
    3: "😐",
    4: "🙂",
    5: "😊",
  };

  return (
    <div className="min-h-screen pb-24 bg-[#fafaf8]">
      <header className="relative bg-gradient-to-br from-stone-900 via-stone-800 to-stone-900 text-white px-6 pt-14 pb-8 overflow-hidden">
        <div className="absolute top-0 right-0 w-48 h-48 bg-gradient-to-br from-gold-400/10 to-transparent rounded-full -translate-y-1/2 translate-x-1/3" />
        <div className="relative">
          <p className="text-[10px] font-semibold text-gold-400 uppercase tracking-[0.2em] mb-2">
            Suivi personnel
          </p>
          <h1 className="text-2xl font-bold font-[family-name:var(--font-playfair)]">
            Journal de seance
          </h1>
          <p className="text-stone-400 text-sm mt-1">
            Suivez votre etat mental et celui de votre cheval
          </p>
        </div>
        <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-gold-400/50 to-transparent" />
      </header>

      <main className="px-5 py-5 max-w-lg mx-auto">
        {!showForm ? (
          <button
            onClick={() => setShowForm(true)}
            className="w-full bg-gradient-to-r from-gold-500 to-gold-600 text-white py-3.5 rounded-xl font-semibold hover:from-gold-600 hover:to-gold-700 transition-all duration-200 mb-6 shadow-md shadow-gold-200 text-sm uppercase tracking-wider"
          >
            + Nouvelle entree
          </button>
        ) : (
          <form
            onSubmit={handleSubmit}
            className="bg-white rounded-2xl shadow-lg border border-stone-100 p-6 mb-6 space-y-6 relative overflow-hidden"
          >
            <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-gold-300 via-gold-400 to-gold-300" />

            <MoodSelector
              value={moodBefore}
              onChange={setMoodBefore}
              label="Mon humeur avant la seance"
            />
            <MoodSelector
              value={moodAfter}
              onChange={setMoodAfter}
              label="Mon humeur apres la seance"
            />

            <div>
              <label className="block text-sm font-medium text-stone-600 mb-2">
                Nom du cheval
              </label>
              <input
                type="text"
                value={horseName}
                onChange={(e) => setHorseName(e.target.value)}
                className="w-full border border-stone-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-gold-400 focus:border-gold-400 transition-colors bg-stone-50/50"
                placeholder="Ex: Caramel"
              />
            </div>

            <MoodSelector
              value={horseMood}
              onChange={setHorseMood}
              label="Humeur du cheval"
            />

            <div>
              <label className="block text-sm font-medium text-stone-600 mb-2">
                Notes / observations
              </label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={3}
                className="w-full border border-stone-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-gold-400 focus:border-gold-400 transition-colors bg-stone-50/50 resize-none"
                placeholder="Comment s'est passee la seance ?"
              />
            </div>

            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="flex-1 py-2.5 border border-stone-200 rounded-xl text-stone-500 hover:bg-stone-50 transition-colors text-sm font-medium"
              >
                Annuler
              </button>
              <button
                type="submit"
                className="flex-1 py-2.5 bg-gradient-to-r from-gold-500 to-gold-600 text-white rounded-xl font-semibold hover:from-gold-600 hover:to-gold-700 transition-all text-sm shadow-md shadow-gold-200"
              >
                Enregistrer
              </button>
            </div>
          </form>
        )}

        {/* Entries list */}
        <div className="space-y-3">
          {entries.map((entry) => (
            <div
              key={entry.id}
              className="bg-white rounded-2xl shadow-sm border border-stone-100 p-5 hover:shadow-md transition-shadow"
            >
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-medium text-stone-500">
                  {new Date(entry.date).toLocaleDateString("fr-FR", {
                    weekday: "long",
                    day: "numeric",
                    month: "long",
                  })}
                </span>
                {entry.horseName && (
                  <span className="text-[10px] bg-gold-50 text-gold-700 px-2.5 py-1 rounded-full font-semibold uppercase tracking-wider">
                    {entry.horseName}
                  </span>
                )}
              </div>
              <div className="flex items-center gap-4 text-sm">
                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] text-stone-400 uppercase tracking-wider font-medium">Avant</span>
                  <span className="text-lg">{moodEmojis[entry.moodBefore]}</span>
                </div>
                <svg className="w-4 h-4 text-gold-300" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                </svg>
                <div className="flex items-center gap-1.5">
                  <span className="text-[10px] text-stone-400 uppercase tracking-wider font-medium">Apres</span>
                  <span className="text-lg">{moodEmojis[entry.moodAfter]}</span>
                </div>
                <div className="ml-auto flex items-center gap-1.5">
                  <span className="text-[10px] text-stone-400 uppercase tracking-wider font-medium">Cheval</span>
                  <span className="text-lg">{moodEmojis[entry.horseMood]}</span>
                </div>
              </div>
              {entry.notes && (
                <p className="text-sm text-stone-400 mt-3 leading-relaxed border-t border-stone-50 pt-3">
                  {entry.notes}
                </p>
              )}
            </div>
          ))}

          {entries.length === 0 && (
            <div className="text-center py-16 text-stone-300">
              <svg className="w-12 h-12 mx-auto mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 6.042A8.967 8.967 0 0 0 6 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 0 1 6 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 0 1 6-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0 0 18 18a8.967 8.967 0 0 0-6 2.292m0-14.25v14.25" />
              </svg>
              <p className="text-stone-400 font-medium">Aucune entree pour le moment</p>
              <p className="text-sm text-stone-300 mt-1">
                Commencez par noter votre premiere seance
              </p>
            </div>
          )}
        </div>
      </main>

      <Navigation />
    </div>
  );
}
