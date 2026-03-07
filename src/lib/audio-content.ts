import { AudioContent } from "@/types";

// Placeholder audio content - URLs will be replaced with real audio files
export const audioContents: AudioContent[] = [
  {
    id: "audio-resp-1",
    title: "Respiration carree guidee",
    description:
      "Seance audio guidee de respiration carree pour calmer le stress avant la monte.",
    category: "respiration",
    duration: 300,
    audioUrl: "/audio/respiration-carree.mp3",
    tags: ["stress", "calme", "avant-seance"],
    target: "cavalier",
  },
  {
    id: "audio-resp-2",
    title: "Coherence cardiaque 5min",
    description:
      "Guidage audio pour une seance de coherence cardiaque de 5 minutes.",
    category: "respiration",
    duration: 300,
    audioUrl: "/audio/coherence-cardiaque.mp3",
    tags: ["coeur", "equilibre", "regulier"],
    target: "cavalier",
  },
  {
    id: "audio-visu-1",
    title: "Visualisation du parcours",
    description:
      "Guidage pour visualiser mentalement votre parcours ou reprise.",
    category: "visualisation",
    duration: 600,
    audioUrl: "/audio/visualisation-parcours.mp3",
    tags: ["parcours", "competition", "preparation"],
    target: "cavalier",
  },
  {
    id: "audio-visu-2",
    title: "Connexion avec votre cheval",
    description:
      "Meditation guidee pour renforcer le lien cavalier-cheval.",
    category: "visualisation",
    duration: 420,
    audioUrl: "/audio/connexion-cheval.mp3",
    tags: ["lien", "confiance", "harmonie"],
    target: "duo",
  },
  {
    id: "audio-focus-1",
    title: "Ancrage et presence en selle",
    description:
      "Exercice audio pour rester ancre et present pendant la monte.",
    category: "focus",
    duration: 300,
    audioUrl: "/audio/ancrage-selle.mp3",
    tags: ["concentration", "present", "en-selle"],
    target: "cavalier",
  },
  {
    id: "audio-relax-1",
    title: "Scan corporel du cavalier",
    description:
      "Relaxation guidee pour relacher toutes les tensions du corps.",
    category: "relaxation",
    duration: 480,
    audioUrl: "/audio/scan-corporel.mp3",
    tags: ["detente", "tensions", "corps"],
    target: "cavalier",
  },
  {
    id: "audio-prep-1",
    title: "Preparation mentale competition",
    description:
      "Seance complete de preparation mentale avant une competition.",
    category: "preparation",
    duration: 900,
    audioUrl: "/audio/preparation-competition.mp3",
    tags: ["competition", "confiance", "performance"],
    target: "cavalier",
  },
  {
    id: "audio-cheval-1",
    title: "Musique apaisante pour le cheval",
    description:
      "Ambiance sonore concue pour apaiser votre cheval au box ou au paddock.",
    category: "relaxation",
    duration: 1200,
    audioUrl: "/audio/musique-cheval.mp3",
    tags: ["cheval", "calme", "box"],
    target: "cheval",
  },
];

export function getAudioByCategory(category: AudioContent["category"]) {
  return audioContents.filter((a) => a.category === category);
}

export function getAudioByTarget(target: AudioContent["target"]) {
  return audioContents.filter((a) => a.target === target);
}

export function getAudioById(id: string) {
  return audioContents.find((a) => a.id === id);
}

export function formatDuration(seconds: number): string {
  const min = Math.floor(seconds / 60);
  const sec = seconds % 60;
  return sec > 0 ? `${min}min ${sec}s` : `${min} min`;
}
