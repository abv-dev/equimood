"use client";

import { useState, useEffect } from "react";
import Navigation from "@/components/Navigation";
import MoodSelector from "@/components/MoodSelector";
import { HorseProfile, HorseObservation, Mood } from "@/types";
import { getHorses, saveHorse, generateId } from "@/lib/storage";

const behaviorOptions = [
  "Calme",
  "Nerveux",
  "Attentif",
  "Distrait",
  "Cooperatif",
  "Resistant",
  "Joueur",
  "Fatigue",
  "Energique",
  "Peureux",
];

export default function ChevalPage() {
  const [horses, setHorses] = useState<HorseProfile[]>([]);
  const [selectedHorse, setSelectedHorse] = useState<HorseProfile | null>(null);
  const [showAddHorse, setShowAddHorse] = useState(false);
  const [showAddObs, setShowAddObs] = useState(false);
  const [newHorseName, setNewHorseName] = useState("");
  const [obsMood, setObsMood] = useState<Mood>(3);
  const [obsBehaviors, setObsBehaviors] = useState<string[]>([]);
  const [obsNotes, setObsNotes] = useState("");

  useEffect(() => {
    const h = getHorses();
    setHorses(h);
    if (h.length > 0) setSelectedHorse(h[0]);
  }, []);

  const handleAddHorse = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newHorseName.trim()) return;
    const horse: HorseProfile = {
      id: generateId(),
      name: newHorseName.trim(),
      observations: [],
    };
    saveHorse(horse);
    const updated = getHorses();
    setHorses(updated);
    setSelectedHorse(horse);
    setNewHorseName("");
    setShowAddHorse(false);
  };

  const handleAddObservation = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedHorse) return;
    const obs: HorseObservation = {
      id: generateId(),
      date: new Date().toISOString().split("T")[0],
      horseId: selectedHorse.id,
      mood: obsMood,
      behavior: obsBehaviors,
      notes: obsNotes,
    };
    const updated = {
      ...selectedHorse,
      observations: [obs, ...selectedHorse.observations],
    };
    saveHorse(updated);
    setSelectedHorse(updated);
    setHorses(getHorses());
    setShowAddObs(false);
    setObsMood(3);
    setObsBehaviors([]);
    setObsNotes("");
  };

  const toggleBehavior = (b: string) => {
    setObsBehaviors((prev) =>
      prev.includes(b) ? prev.filter((x) => x !== b) : [...prev, b]
    );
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
            Suivi equin
          </p>
          <h1 className="text-2xl font-bold font-[family-name:var(--font-playfair)]">
            Mon cheval
          </h1>
          <p className="text-stone-400 text-sm mt-1">
            Suivez le comportement et l&apos;humeur de votre cheval
          </p>
        </div>
        <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-gold-400/50 to-transparent" />
      </header>

      <main className="px-5 py-5 max-w-lg mx-auto">
        {/* Horse selector */}
        <div className="flex gap-2 mb-5 overflow-x-auto pb-2">
          {horses.map((h) => (
            <button
              key={h.id}
              onClick={() => {
                setSelectedHorse(h);
                setShowAddObs(false);
              }}
              className={`px-4 py-2 rounded-full text-xs font-semibold whitespace-nowrap transition-all duration-200 uppercase tracking-wider ${
                selectedHorse?.id === h.id
                  ? "bg-gradient-to-r from-gold-500 to-gold-600 text-white shadow-md shadow-gold-200"
                  : "bg-white text-stone-500 border border-stone-200 hover:border-gold-300"
              }`}
            >
              {h.name}
            </button>
          ))}
          <button
            onClick={() => setShowAddHorse(true)}
            className="px-4 py-2 rounded-full text-xs font-semibold bg-stone-100 text-stone-500 whitespace-nowrap hover:bg-stone-200 transition-colors"
          >
            + Ajouter
          </button>
        </div>

        {/* Add horse form */}
        {showAddHorse && (
          <form
            onSubmit={handleAddHorse}
            className="bg-white rounded-2xl shadow-sm border border-stone-100 p-4 mb-5 flex gap-2"
          >
            <input
              type="text"
              value={newHorseName}
              onChange={(e) => setNewHorseName(e.target.value)}
              placeholder="Nom du cheval"
              className="flex-1 border border-stone-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-gold-400 focus:border-gold-400 bg-stone-50/50"
              autoFocus
            />
            <button
              type="submit"
              className="px-5 py-2.5 bg-gradient-to-r from-gold-500 to-gold-600 text-white rounded-xl text-sm font-semibold shadow-md shadow-gold-200"
            >
              Ajouter
            </button>
          </form>
        )}

        {selectedHorse && (
          <>
            {!showAddObs ? (
              <button
                onClick={() => setShowAddObs(true)}
                className="w-full bg-gradient-to-r from-gold-500 to-gold-600 text-white py-3.5 rounded-xl font-semibold hover:from-gold-600 hover:to-gold-700 transition-all duration-200 mb-6 shadow-md shadow-gold-200 text-sm uppercase tracking-wider"
              >
                + Nouvelle observation
              </button>
            ) : (
              <form
                onSubmit={handleAddObservation}
                className="bg-white rounded-2xl shadow-lg border border-stone-100 p-6 mb-6 space-y-6 relative overflow-hidden"
              >
                <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-gold-300 via-gold-400 to-gold-300" />

                <MoodSelector
                  value={obsMood}
                  onChange={setObsMood}
                  label="Humeur du cheval"
                />

                <div>
                  <label className="block text-sm font-medium text-stone-600 mb-3">
                    Comportement observe
                  </label>
                  <div className="flex flex-wrap gap-2">
                    {behaviorOptions.map((b) => (
                      <button
                        key={b}
                        type="button"
                        onClick={() => toggleBehavior(b)}
                        className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all duration-200 ${
                          obsBehaviors.includes(b)
                            ? "bg-gradient-to-r from-gold-500 to-gold-600 text-white shadow-sm"
                            : "bg-stone-50 text-stone-500 border border-stone-200 hover:border-gold-300"
                        }`}
                      >
                        {b}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-stone-600 mb-2">
                    Notes
                  </label>
                  <textarea
                    value={obsNotes}
                    onChange={(e) => setObsNotes(e.target.value)}
                    rows={3}
                    className="w-full border border-stone-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-gold-400 focus:border-gold-400 bg-stone-50/50 resize-none"
                    placeholder="Observations supplementaires..."
                  />
                </div>

                <div className="flex gap-3">
                  <button
                    type="button"
                    onClick={() => setShowAddObs(false)}
                    className="flex-1 py-2.5 border border-stone-200 rounded-xl text-stone-500 hover:bg-stone-50 transition-colors text-sm font-medium"
                  >
                    Annuler
                  </button>
                  <button
                    type="submit"
                    className="flex-1 py-2.5 bg-gradient-to-r from-gold-500 to-gold-600 text-white rounded-xl font-semibold shadow-md shadow-gold-200 text-sm"
                  >
                    Enregistrer
                  </button>
                </div>
              </form>
            )}

            {/* Observations list */}
            <div className="space-y-3">
              {selectedHorse.observations.map((obs) => (
                <div
                  key={obs.id}
                  className="bg-white rounded-2xl shadow-sm border border-stone-100 p-5 hover:shadow-md transition-shadow"
                >
                  <div className="flex items-center justify-between mb-3">
                    <span className="text-sm font-medium text-stone-500">
                      {new Date(obs.date).toLocaleDateString("fr-FR", {
                        weekday: "long",
                        day: "numeric",
                        month: "long",
                      })}
                    </span>
                    <span className="text-xl">{moodEmojis[obs.mood]}</span>
                  </div>
                  {obs.behavior.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mb-3">
                      {obs.behavior.map((b) => (
                        <span
                          key={b}
                          className="text-[10px] bg-gold-50 text-gold-700 px-2.5 py-1 rounded-full font-semibold uppercase tracking-wider"
                        >
                          {b}
                        </span>
                      ))}
                    </div>
                  )}
                  {obs.notes && (
                    <p className="text-sm text-stone-400 leading-relaxed border-t border-stone-50 pt-3">
                      {obs.notes}
                    </p>
                  )}
                </div>
              ))}

              {selectedHorse.observations.length === 0 && (
                <div className="text-center py-16 text-stone-300">
                  <svg className="w-12 h-12 mx-auto mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12Z" />
                  </svg>
                  <p className="text-stone-400 font-medium">
                    Aucune observation pour {selectedHorse.name}
                  </p>
                </div>
              )}
            </div>
          </>
        )}

        {horses.length === 0 && !showAddHorse && (
          <div className="text-center py-16 text-stone-300">
            <svg className="w-12 h-12 mx-auto mb-3" fill="none" stroke="currentColor" strokeWidth={1} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12Z" />
            </svg>
            <p className="text-stone-400 font-medium">Ajoutez votre premier cheval</p>
          </div>
        )}
      </main>

      <Navigation />
    </div>
  );
}
