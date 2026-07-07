# lol-live-coach

Coach League of Legends personnel en ligne de commande : brief de début de
game, analyse postgame orientée progression bas élo, suivi des stats, et mode
daemon serveur qui poste un débrief sur Discord après chaque game.

Configuré par défaut pour **arcaros#2828** (EUW) — changeable avec `--riot-id`.

## Installation

```bash
pip install -r requirements.txt
```

## Clé API Riot

1. Connecte-toi sur https://developer.riotgames.com/ avec ton compte Riot.
2. Sur le dashboard, copie la **Development API Key** (`RGAPI-...`).
3. ⚠️ Elle **expire toutes les 24 h** : clique « Regenerate API Key » sur la
   même page pour la renouveler, puis mets à jour la variable d'environnement.

Définir `RIOT_API_KEY` :

```bash
# Linux / Mac (ajoute-le à ton ~/.bashrc ou ~/.zshrc pour le rendre permanent)
export RIOT_API_KEY='RGAPI-xxxxxxxx-...'

# Windows (persistant — rouvre ensuite ton terminal)
setx RIOT_API_KEY "RGAPI-xxxxxxxx-..."
```

Si la clé est expirée ou absente, l'outil te l'explique clairement au lieu de
planter.

## Commandes

```bash
python coach.py live            # brief de la game en cours : compos + rôles,
                                # matchup direct, menaces ADC, build conseillé
python coach.py live --watch    # + re-poll toutes les 60 s : durée de game et
                                # rappels de timing (dragon, héraut, moments safe)
python coach.py postgame        # analyse de ta dernière game : CS/min, gold diff,
                                # dégâts/min, morts (minute + zone), vision,
                                # 3 conseils priorisés ; sauvegarde en JSON dans history/
python coach.py progress        # évolution de tes stats sur les dernières games
python coach.py progress -n 20  # ... sur les 20 dernières analyses
python coach.py daemon          # boucle serveur (voir ci-dessous)
```

Notes :
- **Spectator-V5 a ~3 minutes de retard** sur le jeu et ne voit ni le champ
  select ni les objets achetés — d'où les rappels de timing en `--watch`.
- Le rate limit de la dev key (20 req/s, 100 req/2 min) est géré
  automatiquement (l'outil attend au lieu de se faire bloquer).
- Les noms de champions viennent de Data Dragon, mis en cache 24 h dans
  `.cache/`.
- Les timers d'objectifs (dragon 5:00, larves 6:00, héraut 16:00, Atakhan
  20:00, Baron 25:00) sont définis en haut de `advice.py` — ajuste-les si un
  patch les change.

## Mode daemon (serveur Hetzner) : débrief Discord automatique

`python scripts/daemon.py` (ou `python coach.py daemon`) tourne en boucle :
il interroge Match-V5 toutes les 5 min (`--interval` pour changer), et à
chaque **nouvelle game terminée** il lance l'analyse postgame puis fait
rédiger par l'**API Groq** (gratuite : https://console.groq.com/keys) un
debrief coaching riche — kill participation, part des dégâts, CS@10, timing
et zones des morts, comparaison avec l'ADC adverse — envoyé sur un **webhook
Discord**. Sans clé Groq, un résumé basique (mêmes stats + conseils) est
envoyé quand même. Si la clé Riot expire, tu reçois UNE alerte Discord
(pas de spam).

Variables d'environnement : `RIOT_API_KEY`, `DISCORD_WEBHOOK_URL`,
`GROQ_API_KEY` (optionnelle), `GROQ_MODEL` (optionnelle) — voir
`lol-live-coach.env.example`. Le webhook Discord se crée dans : Paramètres du
salon → Intégrations → Webhooks.

### Installation systemd (lancement au boot)

```bash
# Sur le serveur :
sudo useradd -r -s /usr/sbin/nologin lolcoach
sudo mkdir -p /opt/lol-live-coach
sudo cp -r *.py scripts requirements.txt /opt/lol-live-coach/
sudo pip3 install -r /opt/lol-live-coach/requirements.txt
sudo chown -R lolcoach: /opt/lol-live-coach

sudo cp lol-live-coach.service /etc/systemd/system/
sudo cp lol-live-coach.env.example /etc/lol-live-coach.env
sudo nano /etc/lol-live-coach.env        # renseigner les clés
sudo chmod 600 /etc/lol-live-coach.env
sudo systemctl daemon-reload
sudo systemctl enable --now lol-live-coach

# Suivre les logs :
journalctl -u lol-live-coach -f
```

Quand tu renouvelles la clé Riot : édite `/etc/lol-live-coach.env` puis
`sudo systemctl restart lol-live-coach`.

## Structure

```
coach.py       CLI (live / postgame / progress / daemon)
riot_api.py    client API Riot : rate limiting dev key, erreurs claires
ddragon.py     Data Dragon : championId -> nom (cache local 24 h)
advice.py      base coaching : rôles, matchups, menaces ADC, builds, timers
analysis.py    analyse postgame (CS/min, KP, morts + zones, vision, vs ADC adverse)
scripts/daemon.py  mode serveur : poll -> analyse -> Groq -> Discord
history/       une analyse JSON par game (alimente `progress`)
```
