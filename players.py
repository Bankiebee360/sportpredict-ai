"""Historical player performance by competition, player and club."""

import csv
import sys
from collections import defaultdict
from pathlib import Path
from europe import LEAGUES


def players(folder, league):
    prefix = Path(folder) / f"{league}_2025"
    with open(f"{prefix}_fixtures.csv", encoding="utf8") as stream:
        fixtures = {r["fixture_id"]: r for r in csv.DictReader(stream)}
    totals = defaultdict(lambda: [0, 0, 0, 0.0, 0.0])
    names = {}
    seen = set()
    with open(f"{prefix}_appearances.csv", encoding="utf8") as stream:
        for r in csv.DictReader(stream):
            fid, pid = r["fixture_id"], r["player_id"]
            if (fid, pid) in seen:
                raise ValueError("duplicate appearance")
            seen.add((fid, pid))
            club = fixtures[fid][{"h": "home", "a": "away"}[r["side"]]]
            key = pid, club
            names[key] = r["player"]
            for i, k in enumerate(("minutes", "goals", "assists", "xg", "xa")):
                totals[key][i] += float(r[k])
    for (pid, club), (minutes, goals, assists, xg, xa) in totals.items():
        if minutes >= 900:
            yield (
                league,
                pid,
                names[pid, club],
                club,
                int(minutes),
                int(goals),
                int(assists),
                round(xg, 2),
                round(xa, 2),
                round((xg + xa) * 90 / minutes, 4),
            )


if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow(
        "league,id,player,club,minutes,goals,assists,xg,xa,xgi_per90".split(",")
    )
    for league in LEAGUES.values():
        writer.writerows(sorted(players(sys.argv[1], league), key=lambda r: -r[-1]))
