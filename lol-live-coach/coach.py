#!/usr/bin/env python3
"""lol-live-coach — coach LoL en temps réel + analyse postgame.

Commandes :
  python coach.py live [--watch]     Brief de début de game (Spectator-V5)
  python coach.py postgame           Analyse de la dernière game (Match-V5)
  python coach.py progress [-n N]    Évolution des stats sur les N dernières games
  python coach.py daemon             Boucle serveur : nouvelle game -> Discord (voir daemon.py)
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

import advice
import ddragon
from analysis import analyze_match
from riot_api import ApiKeyError, NotFoundError, RiotAPI, RiotAPIError

# --- Configuration par défaut ---------------------------------------------
DEFAULT_RIOT_ID = "arcaros#2828"
HISTORY_DIR = Path(__file__).parent / "history"

console = Console()


def get_api():
    return RiotAPI(os.environ.get("RIOT_API_KEY"))


def resolve_puuid(api, riot_id):
    if "#" not in riot_id:
        raise RiotAPIError(f"Riot ID invalide : « {riot_id} » (format attendu : nom#tag)")
    name, tag = riot_id.split("#", 1)
    return api.get_puuid(name, tag)


def fmt_duration(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


# ---------------------------------------------------------------------------
# live
# ---------------------------------------------------------------------------
def build_team(participants):
    team = []
    for p in participants:
        team.append({
            "champ": ddragon.champ_info(p["championId"]),
            "spells": [p.get("spell1Id"), p.get("spell2Id")],
            "riot_id": p.get("riotId", "?"),
            "puuid": p.get("puuid"),
        })
    return team


def team_table(title, team, roles, color):
    table = Table(title=title, title_style=f"bold {color}", show_lines=False)
    table.add_column("Rôle (estimé)", style="dim")
    table.add_column("Champion", style="bold")
    table.add_column("Sorts")
    table.add_column("Joueur", style="dim")
    order = {r: i for i, r in enumerate(advice.ROLES)}
    for player, role in sorted(zip(team, roles), key=lambda x: order.get(x[1], 9)):
        spells = " + ".join(advice.SPELL_NAMES.get(s, f"#{s}") for s in player["spells"])
        table.add_row(role, player["champ"]["name"], spells, player["riot_id"])
    return table


def show_game_brief(game, puuid):
    participants = game["participants"]
    mine = next(p for p in participants if p.get("puuid") == puuid)
    my_team_id = mine["teamId"]

    allies = build_team([p for p in participants if p["teamId"] == my_team_id])
    enemies = build_team([p for p in participants if p["teamId"] != my_team_id])
    ally_roles = advice.guess_roles(allies)
    enemy_roles = advice.guess_roles(enemies)

    my_champ = ddragon.champ_info(mine["championId"])
    my_index = next(i for i, p in enumerate(allies) if p["puuid"] == puuid)
    my_role = ally_roles[my_index]

    console.rule(f"[bold]GAME EN COURS — {my_champ['name']} ({my_role})[/bold]")
    console.print(f"Durée : {fmt_duration(game.get('gameLength', 0))} "
                  "[dim](Spectator a ~3 min de retard sur le jeu)[/dim]\n")

    console.print(team_table("Équipe alliée", allies, ally_roles, "blue"))
    console.print(team_table("Équipe ennemie", enemies, enemy_roles, "red"))
    console.print()

    if my_role == "?":
        console.print("[yellow]Mode de jeu non standard (ARAM/autre) : "
                      "pas d'analyse de matchup par rôle.[/yellow]")
        return

    # Matchup direct
    opponent = next((e for e, r in zip(enemies, enemy_roles) if r == my_role), None)
    if opponent:
        tips = advice.matchup_tips(my_champ["id"], opponent["champ"])
        body = "\n".join(f"• {t}" for t in tips)
        if my_role == "ADC":
            enemy_supp = next((e for e, r in zip(enemies, enemy_roles)
                               if r == "SUPPORT"), None)
            if enemy_supp:
                body += "\n• " + advice.support_matchup_line(enemy_supp["champ"])
        console.print(Panel(body, title=f"⚔️  Ton matchup : {my_champ['name']} "
                                        f"vs {opponent['champ']['name']}",
                            border_style="cyan"))

    # Menaces pour un ADC
    threats = advice.adc_threats([e["champ"] for e in enemies])
    if threats:
        lines = [f"• [bold red]{name}[/bold red] ({kind}) : {tip}"
                 for name, kind, tip in threats]
        console.print(Panel("\n".join(lines), title="☠️  Menaces principales (pour un ADC)",
                            border_style="red"))
    else:
        console.print(Panel("Pas d'assassin ni d'engage dur en face : tu peux jouer "
                            "plus avancé en fight (mais reste derrière ta frontline).",
                            title="☠️  Menaces", border_style="green"))

    # Build
    builds = advice.build_suggestions(my_champ["id"], [e["champ"] for e in enemies])
    console.print(Panel("\n".join(f"• {b}" for b in builds),
                        title="🛡️  Build conseillé vs cette compo", border_style="yellow"))


def watch_loop(api, puuid, game):
    """Re-poll toutes les 60 s : durée + rappels de timing."""
    console.print("\n[bold]Mode --watch activé[/bold] (Ctrl+C pour quitter). "
                  "Spectator ne montre pas les objets : je te donne les timings clés.\n")
    game_id = game.get("gameId")
    prev_len = game.get("gameLength", 0)
    all_reminders = sorted(advice.OBJECTIVE_TIMERS + advice.SAFETY_REMINDERS)

    while True:
        time.sleep(60)
        try:
            game = api.get_active_game(puuid)
        except NotFoundError:
            console.print("\n[bold green]Game terminée ![/bold green] "
                          "Lance [bold]python coach.py postgame[/bold] pour l'analyse.")
            return
        if game.get("gameId") != game_id:
            console.print("\n[bold]Nouvelle game détectée ![/bold]")
            show_game_brief(game, puuid)
            game_id = game.get("gameId")
            prev_len = game.get("gameLength", 0)
            continue

        cur_len = game.get("gameLength", 0)
        console.print(f"[dim]{datetime.now():%H:%M:%S}[/dim] "
                      f"Durée de game : [bold]{fmt_duration(cur_len)}[/bold]")
        for t, msg in all_reminders:
            if prev_len < t <= cur_len:
                console.print(f"  [yellow]⏰ {fmt_duration(t)} — {msg}[/yellow]")
        upcoming = [(t, m) for t, m in advice.OBJECTIVE_TIMERS if cur_len < t <= cur_len + 120]
        for t, msg in upcoming:
            console.print(f"  [cyan]⏳ Dans {fmt_duration(t - cur_len)} : {msg}[/cyan]")
        prev_len = cur_len


def cmd_live(args):
    api = get_api()
    puuid = resolve_puuid(api, args.riot_id)
    try:
        game = api.get_active_game(puuid)
    except NotFoundError:
        console.print(
            "[yellow]Pas de game en cours détectée.[/yellow]\n"
            "Rappels : Spectator-V5 a ~3 minutes de délai après le début de la game, "
            "et ne voit pas le champ select. Relance la commande après le chargement."
        )
        return 1
    show_game_brief(game, puuid)
    if args.watch:
        watch_loop(api, puuid, game)
    return 0


# ---------------------------------------------------------------------------
# postgame
# ---------------------------------------------------------------------------
def run_postgame_analysis(api, puuid):
    """Fetch + analyse + sauvegarde de la dernière game. Retourne l'analyse."""
    match_ids = api.get_match_ids(puuid, count=1)
    if not match_ids:
        raise RiotAPIError("Aucune game récente trouvée sur ce compte.")
    match_id = match_ids[0]
    match = api.get_match(match_id)
    timeline = api.get_timeline(match_id)
    result = analyze_match(match, timeline, puuid)

    HISTORY_DIR.mkdir(exist_ok=True)
    out = HISTORY_DIR / f"{match_id}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return result


def show_postgame(a):
    outcome = "[bold green]VICTOIRE[/bold green]" if a["win"] else "[bold red]DÉFAITE[/bold red]"
    vs = f" vs {a['opponent_champion']}" if a["opponent_champion"] else ""
    console.rule(f"POSTGAME — {a['champion']} ({a['position']}){vs}")
    kp = (f" · KP [bold]{a['kill_participation']} %[/bold]"
          if a.get("kill_participation") is not None else "")
    console.print(f"{outcome} · {a['duration_min']} min · "
                  f"KDA [bold]{a['kills']}/{a['deaths']}/{a['assists']}[/bold]{kp}\n")

    stats = Table(show_header=True)
    stats.add_column("Stat")
    stats.add_column("Valeur", justify="right")
    stats.add_column("Repère", style="dim")

    cs_style = "green" if a["cs_per_min"] >= 6 else "red"
    stats.add_row("CS/min", f"[{cs_style}]{a['cs_per_min']}[/{cs_style}]", "objectif : 6+")
    if a["cs_at_10"] is not None:
        stats.add_row("CS à 10 min", str(a["cs_at_10"]), "objectif : 60+")
    if a["gold_diff_vs_opponent"] is not None:
        gd = a["gold_diff_vs_opponent"]
        stats.add_row(f"Gold diff vs {a['opponent_champion']}",
                      f"[{'green' if gd >= 0 else 'red'}]{gd:+}[/]", "fin de game")
    if a["gold_diff_at_10"] is not None:
        stats.add_row("Gold diff à 10 min", f"{a['gold_diff_at_10']:+}", "ta lane en early")
    stats.add_row("Dégâts/min", str(a["damage_per_min"]),
                  f"{a['damage_share']} % des dégâts de l'équipe")
    vs_style = "green" if a["vision_per_min"] >= 0.6 else "red"
    stats.add_row("Score de vision", f"[{vs_style}]{a['vision_score']}[/{vs_style}]",
                  f"{a['vision_per_min']}/min · {a['control_wards']} contrôle ward(s)")
    comp = a.get("enemy_adc_comparison")
    if comp:
        stats.add_row(f"Vs ADC adverse ({comp['champion']})",
                      f"CS/min {comp['cs_per_min_diff']:+}",
                      f"dégâts/min {comp['damage_per_min_diff']:+} · "
                      f"golds {comp['gold_diff']:+} · son KDA {comp['kda']}")
    console.print(stats)

    if a["deaths_detail"]:
        deaths = Table(title=f"Tes {len(a['deaths_detail'])} morts", title_style="bold")
        deaths.add_column("Minute", justify="right")
        deaths.add_column("Zone")
        deaths.add_column("Phase", style="dim")
        for d in a["deaths_detail"]:
            deaths.add_row(fmt_duration(d["minute"] * 60), d["zone"], d["phase"])
        console.print(deaths)

    tips = "\n\n".join(f"[bold]{i}.[/bold] {t}" for i, t in enumerate(a["tips"], 1))
    console.print(Panel(tips, title="🎯 Tes 3 priorités pour la prochaine game",
                        border_style="cyan"))
    console.print(f"[dim]Analyse sauvegardée dans history/{a['match_id']}.json[/dim]")


def cmd_postgame(args):
    api = get_api()
    puuid = resolve_puuid(api, args.riot_id)
    result = run_postgame_analysis(api, puuid)
    show_postgame(result)
    return 0


# ---------------------------------------------------------------------------
# progress
# ---------------------------------------------------------------------------
def load_history():
    if not HISTORY_DIR.exists():
        return []
    games = []
    for f in HISTORY_DIR.glob("*.json"):
        try:
            games.append(json.loads(f.read_text()))
        except (ValueError, OSError):
            continue
    games.sort(key=lambda g: g.get("game_end", 0))
    return games


def cmd_progress(args):
    games = load_history()
    if not games:
        console.print("[yellow]Aucun historique. Lance d'abord "
                      "[bold]python coach.py postgame[/bold] après tes games.[/yellow]")
        return 1
    games = games[-args.count:]

    table = Table(title=f"Progression — {len(games)} dernières games analysées")
    for col, justify in [("Date", "left"), ("Champion", "left"), ("Rôle", "left"),
                         ("W/L", "center"), ("KDA", "center"), ("CS/min", "right"),
                         ("Dégâts/min", "right"), ("Vision/min", "right")]:
        table.add_column(col, justify=justify)
    for g in games:
        date = datetime.fromtimestamp(g["game_end"] / 1000).strftime("%d/%m %H:%M")
        table.add_row(
            date, g["champion"], g["position"],
            "[green]W[/green]" if g["win"] else "[red]L[/red]",
            f"{g['kills']}/{g['deaths']}/{g['assists']}",
            f"[{'green' if g['cs_per_min'] >= 6 else 'red'}]{g['cs_per_min']}[/]",
            str(g["damage_per_min"]),
            f"[{'green' if g['vision_per_min'] >= 0.6 else 'red'}]{g['vision_per_min']}[/]",
        )
    console.print(table)

    if len(games) >= 4:
        half = len(games) // 2
        old, new = games[:half], games[half:]

        def avg(gs, key):
            return sum(g[key] for g in gs) / len(gs)

        trend = Table(title="Tendance (moitié ancienne → moitié récente)")
        trend.add_column("Stat")
        trend.add_column("Avant", justify="right")
        trend.add_column("Maintenant", justify="right")
        trend.add_column("", justify="center")
        for label, key, better_up in [("CS/min", "cs_per_min", True),
                                      ("Morts", "deaths", False),
                                      ("Dégâts/min", "damage_per_min", True),
                                      ("Vision/min", "vision_per_min", True)]:
            a, b = avg(old, key), avg(new, key)
            improving = (b > a) if better_up else (b < a)
            arrow = "[green]↗[/green]" if improving else ("[red]↘[/red]" if b != a else "→")
            trend.add_row(label, f"{a:.1f}", f"{b:.1f}", arrow)
        console.print(trend)

    wins = sum(1 for g in games if g["win"])
    console.print(f"\nWinrate sur la période : [bold]{wins}/{len(games)} "
                  f"({wins / len(games) * 100:.0f} %)[/bold]")
    return 0


# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        prog="coach.py",
        description="Coach LoL personnel (live, postgame, progression, daemon).",
    )
    parser.add_argument("--riot-id", default=DEFAULT_RIOT_ID,
                        help=f"Riot ID nom#tag (défaut : {DEFAULT_RIOT_ID})")
    sub = parser.add_subparsers(dest="command", required=True)

    p_live = sub.add_parser("live", help="Brief de la game en cours")
    p_live.add_argument("--watch", action="store_true",
                        help="Re-poll toutes les 60 s avec rappels de timing")
    p_live.set_defaults(func=cmd_live)

    p_post = sub.add_parser("postgame", help="Analyse de la dernière game")
    p_post.set_defaults(func=cmd_postgame)

    p_prog = sub.add_parser("progress", help="Évolution des stats (history/)")
    p_prog.add_argument("-n", "--count", type=int, default=10,
                        help="Nombre de games à afficher (défaut : 10)")
    p_prog.set_defaults(func=cmd_progress)

    p_daemon = sub.add_parser(
        "daemon", help="Boucle serveur : poll Match-V5, analyse chaque nouvelle "
                       "game et envoie un résumé coaching sur Discord (via Groq)")
    p_daemon.add_argument("--interval", type=int, default=300,
                          help="Intervalle de poll en secondes (défaut : 300)")
    p_daemon.set_defaults(func=None)  # résolu ci-dessous (import paresseux)

    args = parser.parse_args()
    try:
        if args.command == "daemon":
            sys.path.insert(0, str(Path(__file__).parent / "scripts"))
            from daemon import run_daemon
            return run_daemon(args)
        return args.func(args)
    except ApiKeyError as exc:
        console.print(f"[bold red]Problème de clé API[/bold red]\n{exc}")
        return 2
    except RiotAPIError as exc:
        console.print(f"[bold red]Erreur API Riot :[/bold red] {exc}")
        return 2
    except KeyboardInterrupt:
        console.print("\n[dim]Arrêt demandé. GLHF ![/dim]")
        return 0


if __name__ == "__main__":
    sys.exit(main())
