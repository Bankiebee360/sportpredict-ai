"""Read local Football-Data and xGTables snapshots. No network access."""

import csv
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ALIASES = {
    "Manchester City": "Man City",
    "Manchester United": "Man United",
    "Newcastle United": "Newcastle",
    "Nottingham Forest": "Nott'm Forest",
    "Wolverhampton Wanderers": "Wolves",
}


def normalize(weights):
    total = sum(weights)
    if not all(math.isfinite(x) and x > 0 for x in weights) or not math.isfinite(total):
        raise ValueError("invalid weights")
    return tuple(x / total for x in weights)


def market(row, prefix):
    odds = [float(row[prefix + k]) for k in "HDA"]
    if any(x <= 1 for x in odds):
        raise ValueError("invalid odds")
    return normalize([1 / x for x in odds])


@dataclass(frozen=True)
class Game:
    day: str
    home: str
    away: str
    goals: tuple
    xg: tuple
    early: tuple
    close: tuple

    @property
    def result(self):
        h, a = self.goals
        return 0 if h > a else 2 if h < a else 1


def load(folder, last=2025):
    games = []
    for year in range(2021, last + 1):
        xrows = {}
        with (Path(folder) / f"x{year}.csv").open(encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                key = tuple(ALIASES.get(row[k], row[k]) for k in ("home", "away"))
                if key in xrows or row["totals_unreliable"] != "false":
                    raise ValueError(f"duplicate or unreliable {key}")
                xrows[key] = row
        path = Path(folder) / f"{year%100}{year%100+1}.csv"
        with path.open(encoding="latin1") as stream:
            for r in csv.DictReader(stream):
                day = datetime.strptime(r["Date"], "%d/%m/%Y").date().isoformat()
                pair = (r["HomeTeam"], r["AwayTeam"])
                x = xrows.pop(pair)
                goals = int(r["FTHG"]), int(r["FTAG"])
                xg = float(x["home_xg"]), float(x["away_xg"])
                if (
                    x["date"] != day
                    or x["score"] != "%d-%d" % goals
                    or not f"{year}-07" < day < f"{year+1}-07"
                    or not all(0 <= v < 30 for v in xg)
                ):
                    raise ValueError(
                        f"mismatched fixture {day} {pair} {x['date']} {x['score']}"
                    )
                game = Game(day, *pair, goals, xg, market(r, "Avg"), market(r, "AvgC"))
                if "HDA"[game.result] != r["FTR"]:
                    raise ValueError(pair)
                games.append(game)
        if xrows or len(games) != 380 * (year - 2020):
            raise ValueError(f"incomplete season {year}")
    return sorted(games, key=lambda g: (g.day, g.home))
