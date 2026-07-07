"""Data Dragon : conversion championId -> nom/tags, avec cache local 24 h."""

import json
import time
from pathlib import Path

import requests

CACHE_FILE = Path(__file__).parent / ".cache" / "champions.json"
CACHE_TTL = 24 * 3600  # secondes

_champions = None  # {int championId: {"id", "name", "tags"}}


def _fetch():
    versions = requests.get(
        "https://ddragon.leagueoflegends.com/api/versions.json", timeout=10
    ).json()
    version = versions[0]
    data = requests.get(
        f"https://ddragon.leagueoflegends.com/cdn/{version}/data/fr_FR/champion.json",
        timeout=10,
    ).json()
    by_key = {
        c["key"]: {"id": c["id"], "name": c["name"], "tags": c["tags"]}
        for c in data["data"].values()
    }
    return {"version": version, "fetched_at": time.time(), "champions": by_key}


def load_champions():
    """Charge le mapping championId -> infos, depuis le cache si récent."""
    global _champions
    if _champions is not None:
        return _champions

    cached = None
    if CACHE_FILE.exists():
        try:
            cached = json.loads(CACHE_FILE.read_text())
        except (ValueError, OSError):
            cached = None

    if cached is None or time.time() - cached.get("fetched_at", 0) > CACHE_TTL:
        try:
            cached = _fetch()
            CACHE_FILE.parent.mkdir(exist_ok=True)
            CACHE_FILE.write_text(json.dumps(cached, ensure_ascii=False))
        except requests.RequestException:
            # Hors ligne : on garde le vieux cache s'il existe.
            if cached is None:
                cached = {"champions": {}}

    _champions = {int(k): v for k, v in cached["champions"].items()}
    return _champions


def champ_info(champion_id):
    return load_champions().get(champion_id, {
        "id": f"Champion{champion_id}",
        "name": f"Champion #{champion_id}",
        "tags": [],
    })


def champ_name(champion_id):
    return champ_info(champion_id)["name"]
