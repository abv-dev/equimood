"""Analyse postgame orientée progression bas élo (Match-V5 + Timeline)."""

CS_TARGET_PER_MIN = 6.0
VISION_TARGET_PER_MIN = 0.6  # correct pour un ADC bas élo


def _map_zone(x, y):
    """Position (x, y) -> zone approximative de la Faille (carte ~15000x15000)."""
    if x < 3000 and y < 3000:
        return "base côté bleu"
    if x > 12000 and y > 12000:
        return "base côté rouge"
    if y < 3800 and x > 3800:
        return "voie du bas"
    if x < 3800 and y > 3800:
        return "voie du haut"
    if abs(x - y) < 2200:
        return "voie du milieu / rivière"
    if x > y:
        return "jungle (moitié bas)"
    return "jungle (moitié haut)"


def _phase(minute):
    if minute < 14:
        return "early"
    if minute < 25:
        return "mid"
    return "late"


def analyze_match(match, timeline, puuid):
    """Retourne un dict d'analyse sérialisable en JSON."""
    info = match["info"]
    me = next(p for p in info["participants"] if p["puuid"] == puuid)
    duration_min = max(info["gameDuration"] / 60.0, 1.0)

    cs = me["totalMinionsKilled"] + me["neutralMinionsKilled"]
    team = [p for p in info["participants"] if p["teamId"] == me["teamId"]]
    team_damage = sum(p["totalDamageDealtToChampions"] for p in team) or 1
    team_kills = sum(p["kills"] for p in team)

    # Vis-à-vis de lane (même teamPosition dans l'équipe adverse)
    opponent = next(
        (p for p in info["participants"]
         if p["teamId"] != me["teamId"]
         and p.get("teamPosition") == me.get("teamPosition")
         and me.get("teamPosition")),
        None,
    )

    analysis = {
        "match_id": match["metadata"]["matchId"],
        "game_end": info.get("gameEndTimestamp", info["gameCreation"]),
        "duration_min": round(duration_min, 1),
        "queue_id": info.get("queueId"),
        "champion": me["championName"],
        "position": me.get("teamPosition") or "?",
        "win": me["win"],
        "kills": me["kills"],
        "deaths": me["deaths"],
        "assists": me["assists"],
        "kill_participation": round((me["kills"] + me["assists"]) / team_kills * 100)
                              if team_kills else None,
        "cs": cs,
        "cs_per_min": round(cs / duration_min, 2),
        "gold": me["goldEarned"],
        "gold_diff_vs_opponent": (me["goldEarned"] - opponent["goldEarned"]) if opponent else None,
        "opponent_champion": opponent["championName"] if opponent else None,
        "damage_to_champions": me["totalDamageDealtToChampions"],
        "damage_per_min": round(me["totalDamageDealtToChampions"] / duration_min),
        "damage_share": round(me["totalDamageDealtToChampions"] / team_damage * 100, 1),
        "vision_score": me["visionScore"],
        "vision_per_min": round(me["visionScore"] / duration_min, 2),
        "control_wards": me.get("visionWardsBoughtInGame", 0),
        "deaths_detail": [],
        "cs_at_10": None,
        "gold_diff_at_10": None,
    }

    # Comparaison avec l'ADC adverse (référence clé pour un main ADC)
    enemy_adc = next(
        (p for p in info["participants"]
         if p["teamId"] != me["teamId"] and p.get("teamPosition") == "BOTTOM"),
        None,
    )
    if enemy_adc:
        e_cs = enemy_adc["totalMinionsKilled"] + enemy_adc["neutralMinionsKilled"]
        analysis["enemy_adc_comparison"] = {
            "champion": enemy_adc["championName"],
            "kda": f"{enemy_adc['kills']}/{enemy_adc['deaths']}/{enemy_adc['assists']}",
            "cs_per_min_diff": round(analysis["cs_per_min"] - e_cs / duration_min, 2),
            "damage_per_min_diff": round(
                analysis["damage_per_min"]
                - enemy_adc["totalDamageDealtToChampions"] / duration_min),
            "gold_diff": me["goldEarned"] - enemy_adc["goldEarned"],
        }
    else:
        analysis["enemy_adc_comparison"] = None

    # --- Timeline : morts + stats à 10 min ---
    tl_info = timeline.get("info", {})
    my_pid = next(
        (p["participantId"] for p in tl_info.get("participants", [])
         if p.get("puuid") == puuid),
        None,
    )
    if my_pid is not None:
        opp_pid = None
        if opponent:
            opp_pid = next(
                (tp["participantId"] for tp in tl_info.get("participants", [])
                 if tp.get("puuid") == opponent["puuid"]),
                None,
            )
        frames = tl_info.get("frames", [])
        for frame in frames:
            for event in frame.get("events", []):
                if (event.get("type") == "CHAMPION_KILL"
                        and event.get("victimId") == my_pid):
                    minute = event["timestamp"] / 60000.0
                    pos = event.get("position", {})
                    analysis["deaths_detail"].append({
                        "minute": round(minute, 1),
                        "zone": _map_zone(pos.get("x", 0), pos.get("y", 0)),
                        "phase": _phase(minute),
                    })
        if len(frames) > 10:
            pf = frames[10]["participantFrames"]
            mine = pf.get(str(my_pid))
            if mine:
                analysis["cs_at_10"] = (mine.get("minionsKilled", 0)
                                        + mine.get("jungleMinionsKilled", 0))
                if opp_pid and pf.get(str(opp_pid)):
                    analysis["gold_diff_at_10"] = (mine.get("totalGold", 0)
                                                   - pf[str(opp_pid)].get("totalGold", 0))

    analysis["tips"] = generate_tips(analysis)
    return analysis


def generate_tips(a):
    """Max 3 conseils concrets, priorisés pour un joueur Bronze/Fer."""
    candidates = []  # (priorité, texte) — plus petit = plus important

    early_deaths = [d for d in a["deaths_detail"] if d["phase"] == "early"]
    if len(early_deaths) >= 3:
        zones = ", ".join(sorted({d["zone"] for d in early_deaths}))
        candidates.append((1, (
            f"{len(early_deaths)} morts avant 14 min ({zones}). En bas élo, survivre à "
            "l'early vaut plus que gagner la lane : joue derrière tes minions, "
            "ward la rivière à 2:30, et recule dès qu'un ennemi disparaît de la map."
        )))

    if a["cs_per_min"] < CS_TARGET_PER_MIN:
        at10 = f" (CS à 10 min : {a['cs_at_10']})" if a["cs_at_10"] is not None else ""
        candidates.append((2, (
            f"CS/min : {a['cs_per_min']} — objectif 6+{at10}. "
            "Chaque vague ratée ≈ 100 golds perdus, plus que la plupart des kills. "
            "Entraîne-toi en outil d'entraînement : 80 CS à 10 min sans ennemi."
        )))

    if a["deaths"] >= 8:
        candidates.append((3, (
            f"{a['deaths']} morts au total. Fixe-toi UNE règle simple la prochaine game : "
            "« je ne me bats jamais sans voir au moins 3 ennemis sur la map »."
        )))

    if a["vision_per_min"] < VISION_TARGET_PER_MIN:
        candidates.append((4, (
            f"Score de vision : {a['vision_score']} ({a['vision_per_min']}/min, "
            f"objectif ≥ {VISION_TARGET_PER_MIN}/min). Achète un contrôle ward à CHAQUE "
            f"retour en base ({a['control_wards']} acheté(s) cette game) et pose ton "
            "trinket dès qu'il est disponible."
        )))

    if a.get("kill_participation") is not None and a["kill_participation"] < 40:
        candidates.append((5, (
            f"Kill participation : {a['kill_participation']} % (vise 50 %+ en ADC). "
            "Tu es trop absent des fights : quand ton équipe bouge sur un objectif "
            "ou un pick, arrête de farm et rejoins-les AVANT que ça commence."
        )))

    if a["position"] == "BOTTOM" and a["damage_share"] < 20:
        candidates.append((6, (
            f"Part des dégâts de l'équipe : {a['damage_share']} % — faible pour un ADC "
            "(vise 25 %+). Souvent un signe que tu meurs trop tôt en fight : "
            "attaque toujours la cible la PLUS PROCHE sans avancer."
        )))

    if (a["gold_diff_vs_opponent"] is not None
            and a["gold_diff_vs_opponent"] < -1500):
        opp = a["opponent_champion"] or "ton vis-à-vis"
        candidates.append((7, (
            f"{abs(a['gold_diff_vs_opponent'])} golds de retard sur {opp}. "
            "Quand tu perds la lane : farme sous tour, ne re-trade pas en étant derrière, "
            "et attends les fights d'équipe pour revenir."
        )))

    if not candidates:
        candidates.append((9, (
            "Game solide sur les fondamentaux ! Prochain palier : améliore ton timing "
            "d'objectifs — sois en position 30 s avant chaque spawn de dragon."
        )))

    candidates.sort(key=lambda c: c[0])
    return [text for _, text in candidates[:3]]
