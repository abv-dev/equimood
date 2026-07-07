"""Mode daemon (serveur) : détecte chaque nouvelle game, l'analyse et poste
un résumé coaching sur Discord.

Boucle : poll Match-V5 toutes les N secondes (défaut 300) -> si nouvelle game :
analyse postgame (sauvegardée dans history/ comme d'habitude) -> résumé
rédigé par l'API Groq -> envoi sur un webhook Discord.

Variables d'environnement :
  RIOT_API_KEY         (obligatoire)
  DISCORD_WEBHOOK_URL  (obligatoire pour l'envoi Discord)
  GROQ_API_KEY         (optionnel : sans elle, résumé basique sans LLM)
  GROQ_MODEL           (optionnel, défaut : llama-3.3-70b-versatile)
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path

import requests

from riot_api import ApiKeyError, NotFoundError, RiotAPIError

STATE_FILE = Path(__file__).parent / ".cache" / "daemon_state.json"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"

GROQ_SYSTEM_PROMPT = (
    "Tu es un coach League of Legends pour un joueur ADC Bronze/Fer (qui joue "
    "aussi Swain mid). On te donne l'analyse JSON de sa dernière game. Rédige en "
    "français un débrief Discord court et motivant : 1 ligne de bilan, les 2-3 "
    "chiffres marquants, puis ses 3 priorités concrètes pour la prochaine game "
    "(reprends celles du JSON en les reformulant). Maximum 1500 caractères, "
    "tutoiement, un peu de mise en forme Discord (gras **...**), pas de blabla."
)


def log(msg):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except (ValueError, OSError):
            pass
    return {}


def save_state(state):
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state))


# ---------------------------------------------------------------------------
# Résumé
# ---------------------------------------------------------------------------
def fallback_summary(a):
    """Résumé sans LLM si Groq est indisponible."""
    outcome = "Victoire ✅" if a["win"] else "Défaite ❌"
    vs = f" vs {a['opponent_champion']}" if a.get("opponent_champion") else ""
    lines = [
        f"**{outcome} — {a['champion']} ({a['position']}){vs}** · "
        f"{a['duration_min']} min · KDA {a['kills']}/{a['deaths']}/{a['assists']}",
        f"CS/min : **{a['cs_per_min']}** (objectif 6+) · Dégâts/min : {a['damage_per_min']} "
        f"({a['damage_share']} % de l'équipe) · Vision : {a['vision_score']}",
        "",
        "**Priorités pour la prochaine game :**",
    ]
    lines += [f"{i}. {t}" for i, t in enumerate(a["tips"], 1)]
    return "\n".join(lines)


def groq_summary(a):
    """Résumé coaching via l'API Groq. Retourne None en cas d'échec."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return None
    try:
        resp = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": os.environ.get("GROQ_MODEL", DEFAULT_GROQ_MODEL),
                "messages": [
                    {"role": "system", "content": GROQ_SYSTEM_PROMPT},
                    {"role": "user", "content": json.dumps(a, ensure_ascii=False)},
                ],
                "temperature": 0.5,
                "max_tokens": 700,
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except (requests.RequestException, KeyError, IndexError) as exc:
        log(f"Groq indisponible ({exc}) : résumé basique utilisé.")
        return None


# ---------------------------------------------------------------------------
# Discord
# ---------------------------------------------------------------------------
def send_discord(content):
    url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not url:
        log("DISCORD_WEBHOOK_URL non définie : résumé affiché ici seulement.")
        print(content, flush=True)
        return
    # Discord limite un message à 2000 caractères : on découpe si besoin.
    chunks, current = [], ""
    for line in content.splitlines(keepends=True):
        if len(current) + len(line) > 1900:
            chunks.append(current)
            current = ""
        current += line
    chunks.append(current or content[:1900])
    for chunk in chunks:
        resp = requests.post(url, json={"content": chunk}, timeout=15)
        resp.raise_for_status()
        time.sleep(1)  # marge vis-à-vis du rate limit webhook


# ---------------------------------------------------------------------------
# Boucle principale
# ---------------------------------------------------------------------------
def run_daemon(args):
    # Imports ici pour éviter un import circulaire avec coach.py
    from coach import get_api, resolve_puuid, run_postgame_analysis

    interval = max(60, args.interval)
    log(f"Daemon démarré : poll Match-V5 toutes les {interval} s pour {args.riot_id}.")

    api = get_api()
    puuid = resolve_puuid(api, args.riot_id)
    state = load_state()
    key_error_notified = False

    # Premier lancement : on mémorise la dernière game SANS la (re)poster,
    # pour ne pas spammer Discord à chaque redémarrage du service.
    if "last_match_id" not in state:
        ids = api.get_match_ids(puuid, count=1)
        state["last_match_id"] = ids[0] if ids else None
        save_state(state)
        log(f"Initialisation : dernière game connue = {state['last_match_id']}.")

    while True:
        try:
            ids = api.get_match_ids(puuid, count=1)
            latest = ids[0] if ids else None
            if latest and latest != state.get("last_match_id"):
                log(f"Nouvelle game détectée : {latest} — analyse en cours…")
                result = run_postgame_analysis(api, puuid)
                summary = groq_summary(result) or fallback_summary(result)
                send_discord(summary)
                state["last_match_id"] = latest
                save_state(state)
                log("Résumé envoyé sur Discord.")
            key_error_notified = False
        except ApiKeyError as exc:
            log(f"CLÉ RIOT EXPIRÉE : {exc}")
            if not key_error_notified:
                try:
                    send_discord(
                        "⚠️ **lol-live-coach** : la clé Riot (dev key) a expiré. "
                        "Renouvelle-la sur https://developer.riotgames.com/ puis "
                        "mets à jour RIOT_API_KEY et redémarre le service :\n"
                        "`sudo systemctl restart lol-live-coach`"
                    )
                except requests.RequestException:
                    pass
                key_error_notified = True
        except NotFoundError:
            pass  # pas de game trouvée : rien à faire
        except (RiotAPIError, requests.RequestException) as exc:
            log(f"Erreur temporaire : {exc}")
        time.sleep(interval)
