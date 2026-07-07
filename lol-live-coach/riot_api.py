"""Client API Riot avec rate limiting adapté à une dev key et erreurs claires.

Dev key : 20 requêtes / 1 s et 100 requêtes / 2 min.
"""

import collections
import json
import time
from pathlib import Path

import requests

# Routing pour un compte EUW
REGION_HOST = "https://europe.api.riotgames.com"   # Account-V1, Match-V5
PLATFORM_HOST = "https://euw1.api.riotgames.com"   # Spectator-V5

CACHE_DIR = Path(__file__).parent / ".cache"


class RiotAPIError(Exception):
    """Erreur générique de l'API Riot."""


class ApiKeyError(RiotAPIError):
    """Clé API absente, invalide ou expirée."""


class NotFoundError(RiotAPIError):
    """Ressource introuvable (404) — ex : pas de game en cours."""


class RateLimiter:
    """Fenêtres glissantes : (durée en s, nb max de requêtes)."""

    def __init__(self, limits=((1.0, 20), (120.0, 100))):
        self.limits = limits
        self.calls = collections.deque()

    def wait(self):
        max_window = max(w for w, _ in self.limits)
        while True:
            now = time.monotonic()
            while self.calls and now - self.calls[0] > max_window:
                self.calls.popleft()
            delay = 0.0
            for window, count in self.limits:
                recent = [t for t in self.calls if now - t <= window]
                if len(recent) >= count:
                    delay = max(delay, window - (now - recent[0]) + 0.05)
            if delay <= 0:
                self.calls.append(now)
                return
            time.sleep(delay)


class RiotAPI:
    def __init__(self, api_key):
        if not api_key:
            raise ApiKeyError(
                "La variable d'environnement RIOT_API_KEY n'est pas définie.\n"
                "Récupère une clé sur https://developer.riotgames.com/ puis :\n"
                "  Linux/Mac : export RIOT_API_KEY='RGAPI-...'\n"
                "  Windows   : setx RIOT_API_KEY \"RGAPI-...\" (puis rouvre le terminal)"
            )
        self.api_key = api_key
        self.limiter = RateLimiter()
        self.session = requests.Session()
        self.session.headers["X-Riot-Token"] = api_key

    def _get(self, url, params=None):
        last_error = None
        for attempt in range(4):
            self.limiter.wait()
            try:
                resp = self.session.get(url, params=params, timeout=10)
            except requests.RequestException as exc:
                last_error = RiotAPIError(f"Erreur réseau vers l'API Riot : {exc}")
                time.sleep(2 ** attempt)
                continue

            if resp.status_code == 200:
                return resp.json()
            if resp.status_code in (401, 403):
                raise ApiKeyError(
                    "Clé API refusée (HTTP {code}) : elle est probablement EXPIRÉE.\n"
                    "Les dev keys expirent toutes les 24 h. Renouvelle-la sur "
                    "https://developer.riotgames.com/ (bouton « Regenerate API Key »)\n"
                    "puis mets à jour RIOT_API_KEY.".format(code=resp.status_code)
                )
            if resp.status_code == 404:
                raise NotFoundError(url)
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", "5"))
                time.sleep(retry_after)
                last_error = RiotAPIError("Rate limit dépassé (429).")
                continue
            if resp.status_code >= 500:
                last_error = RiotAPIError(f"Erreur serveur Riot ({resp.status_code}).")
                time.sleep(2 ** attempt)
                continue
            raise RiotAPIError(
                f"Erreur API Riot {resp.status_code} : {resp.text[:200]}"
            )
        raise last_error or RiotAPIError("Échec après plusieurs tentatives.")

    # ----- Account-V1 -----------------------------------------------------

    def get_puuid(self, game_name, tag_line):
        """Riot ID -> PUUID, avec cache local (le PUUID ne change pas)."""
        CACHE_DIR.mkdir(exist_ok=True)
        cache_file = CACHE_DIR / "account.json"
        cache_key = f"{game_name.lower()}#{tag_line.lower()}"
        cache = {}
        if cache_file.exists():
            try:
                cache = json.loads(cache_file.read_text())
            except (ValueError, OSError):
                cache = {}
        if cache_key in cache:
            return cache[cache_key]

        try:
            data = self._get(
                f"{REGION_HOST}/riot/account/v1/accounts/by-riot-id/"
                f"{game_name}/{tag_line}"
            )
        except NotFoundError:
            raise RiotAPIError(
                f"Riot ID introuvable : {game_name}#{tag_line}. "
                "Vérifie l'orthographe et le tag."
            )
        cache[cache_key] = data["puuid"]
        cache_file.write_text(json.dumps(cache, indent=2))
        return data["puuid"]

    # ----- Spectator-V5 ---------------------------------------------------

    def get_active_game(self, puuid):
        """Game en cours, ou NotFoundError si pas en game.

        Attention : Spectator a ~3 minutes de délai après le début de la game.
        """
        return self._get(
            f"{PLATFORM_HOST}/lol/spectator/v5/active-games/by-summoner/{puuid}"
        )

    # ----- Match-V5 -------------------------------------------------------

    def get_match_ids(self, puuid, count=1):
        return self._get(
            f"{REGION_HOST}/lol/match/v5/matches/by-puuid/{puuid}/ids",
            params={"count": count},
        )

    def get_match(self, match_id):
        return self._get(f"{REGION_HOST}/lol/match/v5/matches/{match_id}")

    def get_timeline(self, match_id):
        return self._get(f"{REGION_HOST}/lol/match/v5/matches/{match_id}/timeline")
