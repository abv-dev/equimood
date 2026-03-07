import { Exercise } from "@/types";

export const exercises: Exercise[] = [
  {
    id: "resp-1",
    title: "Respiration carree",
    description:
      "Technique de respiration pour calmer le systeme nerveux avant une seance.",
    category: "respiration",
    duration: 5,
    steps: [
      "Inspirez pendant 4 secondes",
      "Retenez votre souffle pendant 4 secondes",
      "Expirez pendant 4 secondes",
      "Retenez poumons vides pendant 4 secondes",
      "Repetez 5 a 10 cycles",
    ],
  },
  {
    id: "resp-2",
    title: "Coherence cardiaque",
    description:
      "5 minutes de respiration guidee pour synchroniser coeur et esprit.",
    category: "respiration",
    duration: 5,
    steps: [
      "Inspirez pendant 5 secondes par le nez",
      "Expirez pendant 5 secondes par la bouche",
      "Maintenez un rythme regulier",
      "Concentrez-vous sur la zone du coeur",
      "Continuez pendant 5 minutes (30 cycles)",
    ],
  },
  {
    id: "visu-1",
    title: "Visualisation du parcours",
    description:
      "Parcourez mentalement votre reprise ou parcours avant de monter.",
    category: "visualisation",
    duration: 10,
    steps: [
      "Fermez les yeux et respirez calmement",
      "Imaginez-vous en selle, ressentez le contact",
      "Visualisez chaque mouvement du parcours",
      "Ressentez les sensations de chaque transition",
      "Terminez par une image de reussite",
    ],
  },
  {
    id: "visu-2",
    title: "Connexion cavalier-cheval",
    description:
      "Visualisation pour renforcer le lien avec votre cheval.",
    category: "visualisation",
    duration: 7,
    steps: [
      "Fermez les yeux, respirez profondement",
      "Imaginez votre cheval devant vous",
      "Visualisez une lumiere chaleureuse entre vous",
      "Ressentez la confiance mutuelle",
      "Imaginez une seance harmonieuse ensemble",
    ],
  },
  {
    id: "focus-1",
    title: "Ancrage au present",
    description:
      "Exercice de pleine conscience pour rester concentre en selle.",
    category: "focus",
    duration: 5,
    steps: [
      "Portez attention a 5 choses que vous voyez",
      "Notez 4 sons que vous entendez",
      "Identifiez 3 sensations corporelles",
      "Remarquez 2 odeurs",
      "Goutez 1 saveur dans votre bouche",
    ],
  },
  {
    id: "relax-1",
    title: "Scan corporel",
    description:
      "Detendez chaque partie du corps pour relacher les tensions avant de monter.",
    category: "relaxation",
    duration: 8,
    steps: [
      "Commencez par les pieds, relacher les tensions",
      "Remontez vers les mollets et cuisses",
      "Detendez le bassin et le bas du dos",
      "Relacher les epaules et les bras",
      "Detendez le visage et la machoire",
      "Ressentez tout votre corps detendu",
    ],
  },
];
