"use client";

import { AudioContent } from "@/types";
import { formatDuration } from "@/lib/audio-content";

interface AudioCardProps {
  content: AudioContent;
  onClick: (content: AudioContent) => void;
}

const categoryColors: Record<string, string> = {
  respiration: "from-sky-100 to-sky-50",
  visualisation: "from-violet-100 to-violet-50",
  focus: "from-amber-100 to-amber-50",
  relaxation: "from-emerald-100 to-emerald-50",
  preparation: "from-rose-100 to-rose-50",
};

const categoryIconColors: Record<string, string> = {
  respiration: "text-sky-600",
  visualisation: "text-violet-600",
  focus: "text-amber-600",
  relaxation: "text-emerald-600",
  preparation: "text-rose-600",
};

const categoryIcons: Record<string, React.ReactNode> = {
  respiration: (
    <svg className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
    </svg>
  ),
  visualisation: (
    <svg className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M2.036 12.322a1.012 1.012 0 0 1 0-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178Z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
    </svg>
  ),
  focus: (
    <svg className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 3.75H6A2.25 2.25 0 0 0 3.75 6v1.5M16.5 3.75H18A2.25 2.25 0 0 1 20.25 6v1.5m0 9V18A2.25 2.25 0 0 1 18 20.25h-1.5m-9 0H6A2.25 2.25 0 0 1 3.75 18v-1.5M12 12h.008v.008H12V12Z" />
    </svg>
  ),
  relaxation: (
    <svg className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M15.182 15.182a4.5 4.5 0 0 1-6.364 0M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM9.75 9.75c0 .414-.168.75-.375.75S9 10.164 9 9.75 9.168 9 9.375 9s.375.336.375.75Zm-.375 0h.008v.015h-.008V9.75Zm5.625 0c0 .414-.168.75-.375.75s-.375-.336-.375-.75.168-.75.375-.75.375.336.375.75Zm-.375 0h.008v.015h-.008V9.75Z" />
    </svg>
  ),
  preparation: (
    <svg className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth={1.5} viewBox="0 0 24 24">
      <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 13.5 14.25 2.25l-1.5 5.25H20.25L9.75 21.75l1.5-5.25H3.75Z" />
    </svg>
  ),
};

const targetLabels: Record<string, string> = {
  cavalier: "Cavalier",
  cheval: "Cheval",
  duo: "Duo",
};

export default function AudioCard({ content, onClick }: AudioCardProps) {
  return (
    <button
      onClick={() => onClick(content)}
      className="text-left bg-white rounded-2xl shadow-sm hover:shadow-lg border border-stone-100 overflow-hidden transition-all duration-300 hover:-translate-y-1 w-full group"
    >
      <div
        className={`h-28 bg-gradient-to-br ${categoryColors[content.category] || "from-stone-100 to-stone-50"} flex items-center justify-center relative`}
      >
        <div className={`${categoryIconColors[content.category] || "text-stone-500"} opacity-80 group-hover:scale-110 transition-transform duration-300`}>
          {categoryIcons[content.category] || categoryIcons.relaxation}
        </div>
        <div className="absolute top-3 right-3 bg-white/80 backdrop-blur-sm rounded-full px-2 py-0.5">
          <span className="text-[10px] font-medium text-stone-500 uppercase tracking-wider">
            {targetLabels[content.target]}
          </span>
        </div>
      </div>
      <div className="p-4">
        <p className="text-[10px] font-semibold text-gold-500 uppercase tracking-widest mb-1">
          {content.category}
        </p>
        <h3 className="font-semibold text-stone-800 text-sm leading-snug mb-1.5">
          {content.title}
        </h3>
        <p className="text-xs text-stone-400 line-clamp-2 mb-3 leading-relaxed">
          {content.description}
        </p>
        <div className="flex items-center gap-1.5 text-xs text-gold-500 font-medium">
          <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="10" />
            <polyline points="12,6 12,12 16,14" />
          </svg>
          <span>{formatDuration(content.duration)}</span>
        </div>
      </div>
    </button>
  );
}
