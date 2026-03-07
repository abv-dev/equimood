"use client";

import Link from "next/link";
import Navigation from "@/components/Navigation";
import AudioCard from "@/components/AudioCard";
import AudioPlayer from "@/components/AudioPlayer";
import { audioContents } from "@/lib/audio-content";
import { AudioContent } from "@/types";
import { useState } from "react";

const quickActions = [
  {
    href: "/exercices",
    title: "Seances audio",
    subtitle: "Exercices guides",
    icon: (
      <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" d="M19.114 5.636a9 9 0 0 1 0 12.728M16.463 8.288a5.25 5.25 0 0 1 0 7.424M6.75 8.25l4.72-4.72a.75.75 0 0 1 1.28.53v15.88a.75.75 0 0 1-1.28.53l-4.72-4.72H4.51c-.88 0-1.704-.507-1.938-1.354A9.009 9.009 0 0 1 2.25 12c0-.83.112-1.633.322-2.396C2.806 8.756 3.63 8.25 4.51 8.25H6.75Z" />
      </svg>
    ),
  },
  {
    href: "/journal",
    title: "Journal",
    subtitle: "Noter ma seance",
    icon: (
      <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 6.042A8.967 8.967 0 0 0 6 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 0 1 6 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 0 1 6-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0 0 18 18a8.967 8.967 0 0 0-6 2.292m0-14.25v14.25" />
      </svg>
    ),
  },
  {
    href: "/cheval",
    title: "Mon cheval",
    subtitle: "Suivi comportement",
    icon: (
      <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12Z" />
      </svg>
    ),
  },
  {
    href: "/dashboard",
    title: "Progression",
    subtitle: "Mes tendances",
    icon: (
      <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75ZM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625ZM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z" />
      </svg>
    ),
  },
];

export default function Home() {
  const [selectedAudio, setSelectedAudio] = useState<AudioContent | null>(null);
  const featured = audioContents.slice(0, 4);

  return (
    <div className="min-h-screen pb-24 bg-[#fafaf8]">
      {/* Header */}
      <header className="relative bg-gradient-to-br from-stone-900 via-stone-800 to-stone-900 text-white px-6 pt-14 pb-12 overflow-hidden">
        {/* Decorative gold elements */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-gold-400/10 to-transparent rounded-full -translate-y-1/2 translate-x-1/3" />
        <div className="absolute bottom-0 left-0 w-32 h-32 bg-gradient-to-tr from-gold-400/10 to-transparent rounded-full translate-y-1/2 -translate-x-1/3" />

        <div className="relative">
          <p className="text-[10px] font-semibold text-gold-400 uppercase tracking-[0.2em] mb-2">
            Preparation mentale equestre
          </p>
          <h1 className="text-4xl font-bold font-[family-name:var(--font-playfair)] tracking-tight">
            Equi<span className="text-gold-400">Mood</span>
          </h1>
          <p className="text-stone-400 mt-2 text-sm">
            Cultivez l&apos;harmonie entre le corps et l&apos;esprit
          </p>
        </div>

        {/* Gold accent line */}
        <div className="absolute bottom-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-gold-400/50 to-transparent" />
      </header>

      <main className="px-5 -mt-5 max-w-lg mx-auto">
        {/* Quick actions */}
        <div className="grid grid-cols-2 gap-3 mb-10">
          {quickActions.map((action) => (
            <Link
              key={action.href}
              href={action.href}
              className="bg-white rounded-2xl shadow-sm p-5 border border-stone-100 hover:shadow-lg hover:border-gold-200 transition-all duration-300 group"
            >
              <div className="w-10 h-10 rounded-xl bg-gold-50 text-gold-600 flex items-center justify-center mb-3 group-hover:bg-gold-100 transition-colors">
                {action.icon}
              </div>
              <h3 className="font-semibold text-stone-800 text-sm">
                {action.title}
              </h3>
              <p className="text-xs text-stone-400 mt-0.5">{action.subtitle}</p>
            </Link>
          ))}
        </div>

        {/* Selected audio player */}
        {selectedAudio && (
          <div className="mb-8">
            <AudioPlayer
              content={selectedAudio}
              onComplete={() => setSelectedAudio(null)}
            />
          </div>
        )}

        {/* Featured audio */}
        <section>
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-lg font-bold text-stone-800 font-[family-name:var(--font-playfair)]">
                Seances recommandees
              </h2>
              <div className="w-8 h-0.5 bg-gold-400 mt-1 rounded-full" />
            </div>
            <Link
              href="/exercices"
              className="text-xs text-gold-600 font-semibold uppercase tracking-wider hover:text-gold-700 transition-colors"
            >
              Tout voir
            </Link>
          </div>
          <div className="grid grid-cols-2 gap-3">
            {featured.map((audio) => (
              <AudioCard
                key={audio.id}
                content={audio}
                onClick={setSelectedAudio}
              />
            ))}
          </div>
        </section>
      </main>

      <Navigation />
    </div>
  );
}
