"""Base de connaissances coaching : rôles, matchups, menaces, builds, timers.

Contenu orienté ADC bas élo (Bronze/Fer) + Swain mid.
Les champions sont référencés par leur id Data Dragon (ex : "MissFortune").
"""

from itertools import permutations

ROLES = ["TOP", "JUNGLE", "MID", "ADC", "SUPPORT"]

# Summoner spells (ids Riot)
SPELL_SMITE = 11
SPELL_TELEPORT = 12
SPELL_HEAL = 7
SPELL_NAMES = {
    1: "Purge", 3: "Fatigue", 4: "Flash", 6: "Fantôme", 7: "Soin",
    11: "Châtiment", 12: "Téléportation", 13: "Clarté", 14: "Embrasement",
    21: "Barrière", 32: "Marque",
}

# Champions très majoritairement joués support
SUPPORT_CHAMPS = {
    "Thresh", "Blitzcrank", "Leona", "Nautilus", "Lulu", "Janna", "Soraka",
    "Sona", "Nami", "Yuumi", "Braum", "Rakan", "Alistar", "Pyke", "Zyra",
    "Morgana", "Karma", "Senna", "Milio", "Renata", "Seraphine", "Bard",
    "Zilean", "Taric", "Rell", "Velkoz", "Xerath", "Brand",
}

ASSASSINS = {
    "Zed", "Talon", "Khazix", "Rengar", "Akali", "Katarina", "Fizz",
    "Nocturne", "Evelynn", "Qiyana", "Naafiri", "Diana", "Shaco", "Ekko",
    "LeBlanc", "Kayn", "MasterYi", "Yone", "BelVeth", "Viego",
}

ENGAGE_CHAMPS = {
    "Malphite", "Zac", "Amumu", "Leona", "Nautilus", "Rakan", "Alistar",
    "Vi", "JarvanIV", "Hecarim", "Sejuani", "Kennen", "MonkeyKing",
    "Rell", "Ornn", "Sion", "Nunu", "Gragas", "Maokai", "Camille",
}

TANKS = {
    "Malphite", "Ornn", "Sion", "ChoGath", "Maokai", "Zac", "Sejuani",
    "Rammus", "DrMundo", "Shen", "KSante", "TahmKench", "Nautilus",
    "Leona", "Braum", "Alistar", "Rell", "Amumu", "Galio", "Poppy",
}

HEALING_CHAMPS = {
    "Soraka", "Sona", "Yuumi", "Nami", "Vladimir", "Aatrox", "DrMundo",
    "Swain", "Sylas", "Warwick", "Fiddlesticks", "Maokai", "Illaoi",
    "Briar", "Kayn", "Milio", "Senna",
}

HOOK_SUPPORTS = {"Thresh", "Blitzcrank", "Nautilus", "Pyke"}
POKE_SUPPORTS = {"Zyra", "Xerath", "Velkoz", "Brand", "Karma", "Lux"}
ENCHANTERS = {"Lulu", "Janna", "Soraka", "Sona", "Nami", "Yuumi", "Milio",
              "Seraphine", "Karma", "Renata", "Zilean"}

# ---------------------------------------------------------------------------
# Timers d'objectifs (saison 2025 — ajuste ici si un patch les change)
# ---------------------------------------------------------------------------
OBJECTIVE_TIMERS = [
    (5 * 60, "Premier dragon (respawn ~5 min après chaque prise)"),
    (6 * 60, "Larves du Néant (top river) — ton jungler peut y aller"),
    (16 * 60, "Héraut de la Faille"),
    (20 * 60, "Atakhan"),
    (25 * 60, "Baron Nashor"),
]

SAFETY_REMINDERS = [
    (6 * 60, "Niveau 6 des assassins/mids : recule si tu ne vois pas le mid ennemi."),
    (8 * 60, "Fenêtre de gank classique : garde un ward rivière/tri-bush."),
    (14 * 60, "Tours extérieures fragiles : pousse avec ton support, pas seul."),
    (20 * 60, "Mid game : NE FARM PLUS SEUL sans vision. Groupe avec ton équipe."),
    (25 * 60, "Une mort = Baron/Atakhan perdu. Joue derrière ta frontline."),
]

# ---------------------------------------------------------------------------
# Matchups ADC (toi = ADC, clé = ADC ennemi)
# ---------------------------------------------------------------------------
ADC_MATCHUPS = {
    "Caitlyn": [
        "Range supérieure : ne last-hit pas dans ses trap zones, farme sous tour proprement.",
        "Elle est forte niveaux 1-3 puis stagne : trade quand elle a utilisé son Q ou posé une trap au mauvais endroit.",
        "Évite de rester derrière un minion bas (son passif headshot punit les positions statiques).",
    ],
    "Draven": [
        "Draven gagne quasi tous les trades avec ses haches : NE TRADE PAS quand il a 2 haches en l'air.",
        "Il est fort niveaux 1-6 : joue safe, farme à distance, attends qu'il rate une hache pour répondre.",
        "S'il snowball, il devient injouable : ne lui donne AUCUN kill early, même si tu perds des CS.",
    ],
    "Jinx": [
        "Faible early : c'est TOI qui dois trader niveaux 1-5 avant qu'elle scale.",
        "Attention à ses pièges (E) quand tu la chase ; ne dive jamais quand son passif peut s'activer.",
        "Force les fights avant 25 min, en late elle te dépasse.",
    ],
    "Ashe": [
        "Son ralenti permanent rend les ganks ennemis mortels : garde ta rivière wardée.",
        "Trade quand son Volée (W) est en cooldown, esquive-la en te décalant latéralement.",
        "À partir du 6, respecte la flèche : ne reste pas aligné derrière tes minions à distance.",
    ],
    "KaiSa": [
        "Faible en lane, forte en mid/late : punis-la avant ses 2 objets.",
        "Ne te fais pas isoler : son passif + plasma la rend mortelle sur une cible seule.",
        "Quand elle a son évolution E+R, elle peut te sauter dessus : reste près de ton support.",
    ],
    "Ezreal": [
        "Reste derrière tes minions : sans son Q il ne fait rien. Compte ses Q ratés pour trader.",
        "Il spike à Gantelet/Triforce (~1er objet) : respecte ce power spike.",
        "Il est safe mais faible en DPS soutenu : force des fights longs, pas des pokes.",
    ],
    "Lucian": [
        "Très fort early avec un support agressif : joue loin de lui niveaux 1-6.",
        "Après son dash (E), il a un temps mort : c'est ta fenêtre de trade.",
        "Il retombe en late : survis à la lane et tu gagnes le scaling.",
    ],
    "Samira": [
        "Ne lui donne jamais un fight prolongé : désengage dès qu'elle monte son style de combat.",
        "Son W bloque les projectiles : garde ton sort clé tant qu'elle ne l'a pas utilisé.",
        "Elle a besoin d'être à mêlée pour son ulti : kite en arrière, ne panique pas.",
    ],
    "Vayne": [
        "Très faible early : harcèle-la niveaux 1-6, dénie ses CS.",
        "Ne te bats JAMAIS près d'un mur (Condamnation = stun).",
        "Si la game dépasse 30 min, elle devient monstrueuse : ferme la game vite.",
    ],
    "MissFortune": [
        "Esquive son Q rebond : ne reste pas derrière un minion bas.",
        "Son ulti canalise : un CC l'interrompt, garde ta position hors de son cône en teamfight.",
        "Elle n'a pas de mobilité : un gank de ton jungler la punit fort.",
    ],
    "Tristana": [
        "Son all-in niveau 2-3 avec le saut est violent : ne perds pas le push initial.",
        "Quand son saut (W) est down (~20 s), elle est vulnérable : trade à ce moment.",
        "Ne tanke pas sa charge explosive (E) full stacks sous ta tour.",
    ],
    "Jhin": [
        "Compte ses balles : après la 4e, il recharge — fenêtre de trade gratuite.",
        "Ne marche pas sur ses pièges dans les bushes rivière.",
        "Il n'a pas d'échappatoire : appelle ton jungler.",
    ],
    "Varus": [
        "Poke lourd niveaux 1-6 : ne tanke pas les Q chargés, joue derrière tes minions.",
        "Son ulti root en fight : reste à distance ou derrière ta frontline.",
        "Il est immobile : les ganks fonctionnent très bien contre lui.",
    ],
    "Xayah": [
        "Ne trade pas quand elle a 3+ plumes au sol (son root E).",
        "Son ulti la rend intouchable 1,5 s : ne gaspille pas tes sorts dessus.",
        "Elle est forte en 2v2 : trade quand son support est loin.",
    ],
    "Twitch": [
        "S'il disparaît de la lane, PING MISSING : il gank mid/prépare un all-in furtif.",
        "Achète un contrôle ward pour le bush de lane.",
        "Faible early : bully-le avant le niveau 6.",
    ],
    "Sivir": [
        "Son bouclier absorbe UN sort : fais-lui gaspiller avec un sort mineur avant d'engager le vrai trade.",
        "Elle push très vite : laisse-la push et farme sous tour, demande des ganks.",
        "Faible en 2v2 all-in : force les fights rapprochés.",
    ],
    "Zeri": [
        "Faible early : punis-la niveaux 1-6.",
        "Ne la chase pas quand elle a son ulti : elle kite en s'échappant.",
        "Bloque ses trajectoires de fuite le long des murs.",
    ],
    "Aphelios": [
        "Regarde ses armes : arme verte (sniper) = poke, respecte la range ; flammes = burst.",
        "Sans mobilité ni CC fiable selon les armes : les ganks le punissent.",
        "Faible early game : c'est ta fenêtre.",
    ],
    "KogMaw": [
        "Ultra faible early : bully-le sans pitié niveaux 1-8.",
        "En late il te fond en 2 s : ne l'approche jamais sans que ses protections soient tombées.",
        "Force les fights avant ses 3 objets.",
    ],
    "Nilah": [
        "Mêlée pure : kite-la, ne la laisse JAMAIS arriver au contact gratuitement.",
        "Son W esquive les attaques à distance : arrête d'auto pendant ce buff.",
        "Très forte en fight prolongé grâce au heal partagé : burst ou désengage.",
    ],
}

# Matchups Swain mid (toi = Swain, clé = mid ennemi)
SWAIN_MATCHUPS = {
    "Zed": [
        "Après son 6, garde ton E pour son ulti : root à la sortie de l'ombre.",
        "Achète Sablier de Zhonya en 2e objet, il annule son ulti.",
        "Farme à distance avec ton Q quand il a l'avantage, tu le dépasses en teamfight.",
    ],
    "Yasuo": [
        "Son Mur de vent bloque ton E et ton Q : force-le à l'utiliser avant d'engager.",
        "Il doit dash sur les minions pour t'atteindre : recule quand la vague arrive sur toi.",
        "Ton ulti gagne le 1v1 s'il engage sans mur : laisse-le venir à toi.",
    ],
    "Ahri": [
        "Esquive son charme (E) derrière les minions : sans lui elle ne peut pas t'all-in.",
        "Elle est plus mobile : ne gaspille pas ton E de loin, attends son dash.",
        "En teamfight tu es plus utile qu'elle : joue front-to-back avec ton équipe.",
    ],
    "Syndra": [
        "Elle te poke plus fort : gère la distance et rush tes bottes.",
        "Son stun (E) demande une sphère : compte-les et avance quand elle n'en a pas.",
        "Après ton 6, son burst ne suffit pas toujours à te tuer sous ulti : bait son ulti puis engage.",
    ],
    "Katarina": [
        "Garde ton E POUR son engage : un root sur elle = elle meurt.",
        "Ne reste pas près de ses dagues au sol.",
        "Ping missing dès qu'elle quitte la lane, elle roam beaucoup.",
    ],
    "Lux": [
        "Esquive son Q derrière les minions, c'est son seul outil de pick.",
        "Une fois son Q down (~10 s), engage : elle est sans défense au corps à corps.",
        "Ton ulti tanke son burst : elle ne peut pas te 100-0 après ton 6 si tu es full vie.",
    ],
    "Vex": [
        "Son passif punit... rien chez toi (peu de dashes) : bon matchup, joue les trades longs.",
        "Esquive sa peur (Q/passif) en trade court, puis engage quand son passif est down.",
        "Attention à son ulti reset en teamfight si tu es low.",
    ],
    "Annie": [
        "Compte ses stacks de passif : à 4 (yeux qui brillent), NE reste PAS à portée de son flash-Tibbers.",
        "Elle est très courte portée : poke-la avec Q sans t'exposer.",
        "Après ton 6, tu gagnes le fight prolongé si tu évites le stun initial.",
    ],
    "Viktor": [
        "Il te dépasse en scaling de poke : force les fights avant ses upgrades.",
        "Esquive sa Gravity Field (W) : ne te bats pas dedans.",
        "Ton all-in niveau 6 est plus fort que le sien : cherche le fight à ce timing.",
    ],
    "Orianna": [
        "Repère la boule : si elle est sur un allié proche, écarte-toi (son ulti punit les groupes).",
        "Elle te poke : trade quand son Q-W est en cooldown.",
        "En teamfight, ton ulti zone mieux : engage sur elle en priorité.",
    ],
    "Malzahar": [
        "Son ulti te supprime : achète QSS (Ciseaux mercuriels) si la game s'éternise.",
        "Tue ses voidlings, casse son bouclier passif avec ton Q avant de trade.",
        "Push et roam bot : il ne peut pas te suivre en early.",
    ],
    "Fizz": [
        "Garde ton E pour quand il saute sur toi : le root le tue.",
        "Son E (saut sur trident) l'immunise : ne gaspille pas tes sorts pendant.",
        "Zhonya 2e objet annule son ulti requin.",
    ],
}

GENERIC_MATCHUP_BY_TAG = {
    "Marksman": [
        "Matchup ADC standard : trade quand ses sorts clés sont en cooldown.",
        "Regarde qui a le meilleur early (souvent celui avec le plus de range niveau 1-3).",
    ],
    "Assassin": [
        "Assassin en face : joue derrière tes minions, garde ton Flash pour son engage.",
        "Après son niveau 6, ne t'éloigne jamais de ton équipe sans vision.",
    ],
    "Mage": [
        "Mage en face : esquive le sort de CC principal derrière les minions.",
        "Trade dans les fenêtres de cooldown, ne tanke pas le poke gratuit.",
    ],
    "Fighter": [
        "Bruiser en face : kite en arrière, ne le laisse pas arriver au contact gratuitement.",
    ],
    "Tank": [
        "Tank en face : ne gaspille pas tes sorts dessus en fight, vise les cibles molles derrière.",
    ],
    "Support": [
        "Trade quand ses sorts de protection/CC sont en cooldown.",
    ],
}


# ---------------------------------------------------------------------------
# Rôles
# ---------------------------------------------------------------------------
def guess_roles(team):
    """Devine les rôles d'une équipe de 5 (heuristique spells + tags).

    `team` : liste de dicts {"champ": info_ddragon, "spells": [id1, id2]}.
    Retourne la liste des rôles alignée sur l'ordre de `team`.
    """
    def score(player, role):
        tags = player["champ"].get("tags", [])
        cid = player["champ"]["id"]
        spells = player.get("spells", [])
        s = 0
        if role == "JUNGLE":
            s += 100 if SPELL_SMITE in spells else -50
        elif role == "SUPPORT":
            if cid in SUPPORT_CHAMPS:
                s += 80
            if "Support" in tags:
                s += 40
            if SPELL_SMITE in spells:
                s -= 60
        elif role == "ADC":
            if "Marksman" in tags:
                s += 70
            if SPELL_HEAL in spells:
                s += 15
            if cid in SUPPORT_CHAMPS:
                s -= 40
        elif role == "MID":
            if "Mage" in tags or "Assassin" in tags:
                s += 45
            if cid in SUPPORT_CHAMPS:
                s -= 30
        elif role == "TOP":
            if "Fighter" in tags or "Tank" in tags:
                s += 45
            if SPELL_TELEPORT in spells:
                s += 20
        return s

    if len(team) != 5:  # mode de jeu non standard (ARAM…)
        return ["?"] * len(team)

    best, best_total = None, float("-inf")
    for perm in permutations(range(5)):
        total = sum(score(team[i], ROLES[r]) for r, i in enumerate(perm))
        if total > best_total:
            best_total, best = total, perm
    roles = [None] * 5
    for r, i in enumerate(best):
        roles[i] = ROLES[r]
    return roles


# ---------------------------------------------------------------------------
# Conseils
# ---------------------------------------------------------------------------
def matchup_tips(my_champ_id, enemy_champ):
    """Conseils pour mon matchup direct."""
    enemy_id = enemy_champ["id"]
    if my_champ_id == "Swain" and enemy_id in SWAIN_MATCHUPS:
        return SWAIN_MATCHUPS[enemy_id]
    if enemy_id in ADC_MATCHUPS:
        return ADC_MATCHUPS[enemy_id]
    for tag in enemy_champ.get("tags", []):
        if tag in GENERIC_MATCHUP_BY_TAG:
            return GENERIC_MATCHUP_BY_TAG[tag]
    return ["Matchup peu courant : joue standard, trade quand ses cooldowns sont down."]


def support_matchup_line(enemy_support):
    cid = enemy_support["id"]
    if cid in HOOK_SUPPORTS:
        return (f"Support ennemi {enemy_support['name']} (hook/engage) : reste derrière "
                "tes minions EN PERMANENCE, un grab = une mort.")
    if cid in POKE_SUPPORTS:
        return (f"Support ennemi {enemy_support['name']} (poke) : ne tanke pas le poke "
                "gratuit, trade all-in quand ses sorts sont en cooldown.")
    if cid in ENCHANTERS:
        return (f"Support ennemi {enemy_support['name']} (enchanteur) : focus l'ADC, "
                "force-les à gaspiller les boucliers/heals avant l'all-in.")
    return f"Support ennemi {enemy_support['name']} : identifie son pattern avant de trade."


def adc_threats(enemy_champs):
    """Menaces principales pour un ADC dans la compo ennemie."""
    threats = []
    for champ in enemy_champs:
        cid = champ["id"]
        if cid in ASSASSINS:
            threats.append((champ["name"], "assassin",
                            "peut te one-shot : reste près de ton équipe après son niveau 6"))
        elif cid in ENGAGE_CHAMPS:
            threats.append((champ["name"], "engage",
                            "peut t'initier dessus : garde ton Flash et joue derrière ta frontline"))
    return threats


def build_suggestions(my_champ_id, enemy_champs):
    """Suggestions d'objets selon la compo ennemie."""
    ids = {c["id"] for c in enemy_champs}
    tags = [t for c in enemy_champs for t in c.get("tags", [])]
    n_tanks = len(ids & TANKS) + sum(1 for c in enemy_champs
                                     if "Tank" in c.get("tags", []) and c["id"] not in TANKS)
    n_ap = sum(1 for c in enemy_champs if "Mage" in c.get("tags", []))
    n_assassins = len(ids & ASSASSINS)
    n_healers = len(ids & HEALING_CHAMPS)
    n_cc = len(ids & ENGAGE_CHAMPS) + len(ids & HOOK_SUPPORTS)

    tips = []
    is_ap_me = my_champ_id == "Swain"
    if is_ap_me:
        tips.append("Core Swain : Tourment de Liandry + Rylai, ton kit aime les fights longs.")
        if n_assassins >= 1:
            tips.append("Assassin en face → Sablier de Zhonya en 2e/3e objet.")
        if n_healers >= 1:
            tips.append("Soins en face → Morellonomicon (anti-heal) tôt.")
        if n_cc >= 2:
            tips.append("Beaucoup d'engage → Voile de la banshee ou Zhonya pour survivre au pick.")
        if n_tanks >= 2:
            tips.append("2+ tanks → garde Liandry en 1er, ajoute la pénétration magique (Void Staff) en 3e-4e.")
    else:
        tips.append("Garde ton build ADC habituel pour les 2 premiers objets, ne réinvente pas la roue.")
        if n_tanks >= 2:
            tips.append("2+ tanks → Rappel du seigneur Dominik (pénétration d'armure) en 3e objet.")
        if n_healers >= 1:
            tips.append("Soins en face (ex : " + ", ".join(sorted(ids & HEALING_CHAMPS)) +
                        ") → un objet anti-heal (Rappel mortel) dès le 3e objet.")
        if n_assassins >= 2:
            tips.append("2+ assassins → Ange gardien ou Sablier en 3e/4e objet, ta survie > tes dégâts.")
        if n_cc >= 2:
            tips.append("Beaucoup de CC → Ciseaux mercuriels (QSS) si tu te fais catch souvent.")
        if n_ap >= 3:
            tips.append("Compo très AP → Danse de la mort/Mercurial en défensif, bottes Mercure envisageables.")
    if len(tips) == 1:
        tips.append("Compo ennemie standard : build classique, concentre-toi sur le farm et le positionnement.")
    return tips
