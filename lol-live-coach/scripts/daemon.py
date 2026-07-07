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
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # permet `python scripts/daemon.py` en direct

from riot_api import ApiKeyError, NotFoundError, RiotAPIError

STATE_FILE = ROOT / ".cache" / "daemon_state.json"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"

GROQ_SYSTEM_PROMPT = (
    "Tu es un coach League of Legends pour un joueur ADC Bronze/Fer (qui joue "
    "aussi Swain mid). On te donne l'analyse JSON de sa dernière game. Rédige en "
    "français un débrief Discord riche et motivant, structuré ainsi :\n"
    "1. Une ligne de bilan (résultat, champion, matchup).\n"
    "2. Les chiffres clés commentés : kill participation, part des dégâts de "
    "l'équipe (damage_share), CS/min et CS à 10 min (cs_at_10), timing/zones "
    "des morts (deaths_detail — signale un pattern : morts early répétées, "
    "morts isolées, etc.).\n"
    "3. La comparaison avec l'ADC adverse (enemy_adc_comparison : diff de "
    "CS/min, de dégâts/min et de golds) — dis franchement s'il a fait mieux "
    "et sur quoi.\n"
    "4. Ses 3 priorités concrètes pour la prochaine game (reprends `tips` en "
    "les reformulant).\n"
    "Maximum 1800 caractères, tutoiement, mise en forme Discord (gras **...**, "
    "listes), pas de blabla ni d'intro."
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
    kp = (f" · KP {a['kill_participation']} %"
          if a.get("kill_participation") is not None else "")
    cs10 = f" · CS@10 : {a['cs_at_10']}" if a.get("cs_at_10") is not None else ""
    lines = [
        f"**{outcome} — {a['champion']} ({a['position']}){vs}** · "
        f"{a['duration_min']} min · KDA {a['kills']}/{a['deaths']}/{a['assists']}{kp}",
        f"CS/min : **{a['cs_per_min']}** (objectif 6+){cs10} · "
        f"Dégâts/min : {a['damage_per_min']} ({a['damage_share']} % de l'équipe) · "
        f"Vision : {a['vision_score']}",
    ]
    if a["deaths_detail"]:
        deaths = ", ".join(f"{d['minute']:.0f} min ({d['zone']})"
                           for d in a["deaths_detail"][:6])
        lines.append(f"Morts : {deaths}")
    comp = a.get("enemy_adc_comparison")
    if comp:
        lines.append(
            f"Vs ADC adverse ({comp['champion']}, KDA {comp['kda']}) : "
            f"CS/min {comp['cs_per_min_diff']:+}, dégâts/min "
            f"{comp['damage_per_min_diff']:+}, golds {comp['gold_diff']:+}"
        )
    lines += ["", "**Priorités pour la prochaine game :**"]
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


if __name__ == "__main__":
    import argparse

    from coach import DEFAULT_RIOT_ID

    parser = argparse.ArgumentParser(
        description="Daemon lol-live-coach : nouvelle game -> analyse -> Groq -> Discord.")
    parser.add_argument("--riot-id", default=DEFAULT_RIOT_ID)
    parser.add_argument("--interval", type=int, default=300,
                        help="Intervalle de poll en secondes (défaut : 300)")
    cli_args = parser.parse_args()
    try:
        sys.exit(run_daemon(cli_args))
    except (ApiKeyError, RiotAPIError) as exc:
        log(f"ERREUR : {exc}")
        sys.exit(2)
    except KeyboardInterrupt:
        log("Arrêt demandé.")
