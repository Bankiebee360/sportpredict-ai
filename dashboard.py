"""Build a portable Sporton AI dashboard with a dated, refreshable fixture snapshot."""

import argparse, csv, gzip, json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen
from europe import load_games
from sporton import analyse, metrics

LEAGUES = {
    "E0": ("eng.1", "Premier League"),
    "SP1": ("esp.1", "La Liga"),
    "D1": ("ger.1", "Bundesliga"),
    "I1": ("ita.1", "Serie A"),
    "F1": ("fra.1", "Ligue 1"),
}
ALIASES = dict(pair.split("=") for pair in """Leeds United=Leeds
Manchester United=Man United
Manchester City=Man City
Brighton & Hove Albion=Brighton
Newcastle United=Newcastle
Ipswich Town=Ipswich
AFC Bournemouth=Bournemouth
Coventry City=Coventry
Nottingham Forest=Nott'm Forest
Hull City=Hull
Tottenham Hotspur=Tottenham
Real Betis=Betis
Alavés=Alaves
Atlético Madrid=Ath Madrid
Rayo Vallecano=Vallecano
Real Sociedad=Sociedad
Celta Vigo=Celta
Málaga=Malaga
Athletic Club=Ath Bilbao
Racing Santander=Santander
Deportivo=La Coruna
Espanyol=Espanol
Internazionale=Inter
AS Roma=Roma
AC Milan=Milan
AJ Auxerre=Auxerre
AS Monaco=Monaco
Le Havre AC=Le Havre
Paris Saint-Germain=Paris SG
Stade Rennais=Rennes
Bayern Munich=Bayern Munich
Borussia Dortmund=Dortmund
Eintracht Frankfurt=Ein Frankfurt
Bayer Leverkusen=Leverkusen
Borussia Mönchengladbach=M'gladbach
SC Freiburg=Freiburg
VfB Stuttgart=Stuttgart
FC Augsburg=Augsburg
1. FC Union Berlin=Union Berlin
1. FC Köln=FC Koln
Mainz 05=Mainz
TSG Hoffenheim=Hoffenheim
Hamburg SV=Hamburg
SC Paderborn 07=Paderborn
SV Elversberg=Elversberg""".splitlines())


def feed(league, path):
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{LEAGUES[league][0]}/{path}"
    try:
        with urlopen(url, timeout=12) as r:
            data = r.read()
        return json.loads(
            gzip.decompress(data) if data.startswith(b"\x1f\x8b") else data
        )
    except (OSError, ValueError):
        return {}


def lineup(data):
    result = {}
    for side in data.get("rosters", []):
        names = [
            r["athlete"]["displayName"]
            for r in side.get("roster", [])
            if r.get("starter")
        ]
        if len(names) == 11:
            result[side["homeAway"]] = names
    return result


def availability(data):
    notes = {}
    for team in data.get("injuries", []):
        for item in team.get("injuries", []):
            player = item.get("athlete", {})
            tid = str(team.get("id") or player.get("team", {}).get("id", ""))
            if tid and player.get("displayName"):
                notes.setdefault(tid, []).append(
                    f'{player["displayName"]} · {item.get("status","Reported")} {item.get("type",{}).get("description","")}'
                )
    return notes


def build(folder, now, days, extra):
    date = now.date()
    report = {}
    forecasts = {}
    rows = []
    for code in LEAGUES:
        games = load_games(folder, code, date.isoformat())
        results, forecasts[code] = analyse(games)
        rows.extend(results)
        report[code] = metrics(results)
    report["All"] = metrics(rows)
    tasks = [
        (code, "scoreboard?dates=" + (date + timedelta(days=d)).strftime("%Y%m%d"))
        for code in LEAGUES
        for d in range(days)
    ]
    tasks.extend((code, "injuries") for code in LEAGUES)
    with ThreadPoolExecutor(5) as pool:
        data = dict(zip(tasks, pool.map(lambda t: feed(*t), tasks)))
    fixtures = {}
    failures = sum(
        "events" not in v for (_, path), v in data.items() if path != "injuries"
    )
    for (code, path), payload in data.items():
        notes = availability(data[code, "injuries"])
        for e in payload.get("events", []):
            if e["status"]["type"]["name"] != "STATUS_SCHEDULED":
                continue
            start = datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
            if start <= now:
                continue
            teams = {
                t["homeAway"]: t["team"] for t in e["competitions"][0]["competitors"]
            }
            names = [teams[k]["displayName"] for k in ("home", "away")]
            keys = [ALIASES.get(n, n) for n in names]
            try:
                p = forecasts[code](*keys)
            except ValueError:
                p = None
            eid = str(e["id"])
            if not eid.isdecimal():
                continue
            xi = (
                lineup(feed(code, "summary?event=" + eid))
                if start - now <= timedelta(hours=3)
                else {}
            )
            news = [n for t in teams.values() for n in notes.get(str(t["id"]), [])]
            for r in extra:
                if r["event_id"] == eid and r["status"] in (
                    "injured",
                    "suspended",
                    "doubtful",
                    "available",
                ):
                    news.append(f'{r["player"]} · {r["status"]} ({r["source"]})')
            fixtures[eid] = dict(
                id=eid, league=code, time=e["date"], teams=names, p=p, xi=xi, notes=news
            )
    return dict(
        asof=now.isoformat(),
        leagues={k: v[1] for k, v in LEAGUES.items()},
        metrics=report,
        fixtures=sorted(fixtures.values(), key=lambda f: f["time"]),
        failed=failures,
        days=days,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder")
    cli.add_argument("--output", default="Sporton_AI.html")
    cli.add_argument("--availability")
    cli.add_argument("--days", type=int, choices=range(1, 15), default=5)
    args = cli.parse_args()
    extra = []
    if args.availability:
        with open(args.availability, encoding="utf-8-sig") as f:
            extra = list(csv.DictReader(f))
    payload = build(args.folder, datetime.now(timezone.utc), args.days, extra)
    template = Path(__file__).with_name("dashboard.html").read_text(encoding="utf8")
    Path(args.output).write_text(
        template.replace(
            "/*SPORTON_DATA*/", json.dumps(payload).replace("<", "\\u003c")
        ),
        encoding="utf8",
    )
    print(
        len(payload["fixtures"]),
        "fixtures,",
        payload["failed"],
        "unavailable league-days",
    )
