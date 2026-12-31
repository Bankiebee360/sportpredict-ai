"""Five-league, date-ordered football evaluation."""

import argparse
import csv
from datetime import date, datetime
from itertools import groupby
from math import exp, log
from pathlib import Path
from statistics import fmean

from goals import Engine, scorelines
from market import Game, market
from validate import score, pick, interval

LEAGUES = {
    "E0": "epl",
    "SP1": "la-liga",
    "D1": "bundesliga",
    "I1": "serie-a",
    "F1": "ligue-1",
}
START = "2026-07-01"


def load_games(folder, league, until):
    games = []
    seen = set()
    for y in range(21, 27):
        path = Path(folder) / f"{y}{y+1}_{league}.csv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if not row.get("FTR"):
                    continue
                day = datetime.strptime(row["Date"], "%d/%m/%Y").date().isoformat()
                if day > until:
                    continue
                h, a = row["HomeTeam"], row["AwayTeam"]
                key = (y, h, a)
                if (
                    not h
                    or not a
                    or h == a
                    or key in seen
                    or row["Div"] != league
                    or not f"20{y}-07" < day < f"20{y+1}-07"
                ):
                    raise ValueError((key, day))
                seen.add(key)
                goals = int(row["FTHG"]), int(row["FTAG"])
                xg = (
                    tuple(float(row[k]) for k in ("HxG", "AxG"))
                    if row.get("HxG") and row.get("AxG")
                    else goals
                )
                close = (
                    market(row, "AvgC")
                    if day >= START and all(row.get("AvgC" + k) for k in "HDA")
                    else ()
                )
                g = Game(day, h, a, goals, xg, (), close)
                if (
                    min(goals) < 0
                    or not all(0 <= v < 30 for v in xg)
                    or "HDA"[g.result] != row["FTR"]
                ):
                    raise ValueError(key)
                games.append(g)
    return sorted(games, key=lambda g: g.day)


def dc(home, away, rho):
    # Low-score correction shifts equal mass between (0,0)/(1,1) and (0,1)/(1,0).
    if min(1 - home * away * rho, 1 + home * rho, 1 + away * rho, 1 - rho) <= 0:
        raise ValueError("invalid low-score factor")
    h, d, a = scorelines(home, away)[0]
    shift = exp(-home - away) * home * away * rho
    return h + shift, d - 2 * shift, a + shift


def estimate(rows):
    factors = {
        (0, 0): lambda h, a: -h * a,
        (1, 0): lambda h, a: a,
        (0, 1): lambda h, a: h,
        (1, 1): lambda h, a: -1,
    }
    values = [factors[g.goals](*rates) for g, rates, _ in rows if g.goals in factors]
    return max(
        [i / 100 for i in range(-15, 4)],
        key=lambda r: sum(log(1 + r * v) for v in values) - 20 * r * r,
    )


def raw(games, engine):
    for _, group in groupby(games, key=lambda g: g.day):
        batch = list(group)
        for g in batch:
            p = engine.predict(g.home, g.away)
            yield g, tuple(min(5, v) for v in p["goals"]), p["Elo"]
        for g in batch:
            engine.learn(g)


def features(rates, elo, p):
    x = log(elo[0] / elo[2])
    z = log(p[0] / p[2])
    return (1.0, abs(x), abs(z), sum(rates) - 2.8, 10 * (p[1] - 0.25)), (1.0, x, z)


def probability(w, x):
    return 1 / (1 + exp(-sum(a * b for a, b in zip(w, x))))


def fit(samples):
    # Ridge logistic regression using deterministic batch gradient descent.
    w = [0.0] * len(samples[0][0])
    for _ in range(100):
        gradient = [0.0] + [0.01 * v for v in w[1:]]
        for x, y in samples:
            error = (probability(w, x) - y) / len(samples)
            for i, v in enumerate(x):
                gradient[i] += error * v
        w = [v - 0.65 * e for v, e in zip(w, gradient)]
    return w


def train(rows):
    rho = estimate(rows)
    draws, decisive = [], []
    for g, r, e in rows:
        u, v = features(r, e, dc(*r, rho))
        draws.append((u, g.result == 1))
        if g.result != 1:
            decisive.append((v, g.result == 0))
    return rho, fit(draws), fit(decisive)


def predict(model, r, e):
    rho, wd, wh = model
    p = dc(*r, rho)
    u, v = features(r, e, p)
    d = probability(wd, u)
    h = probability(wh, v)
    return {"Elo": e, "DC": p, "Ensemble": ((1 - d) * h, d, (1 - d) * (1 - h))}


def run(games):
    engine = Engine()
    rows = list(raw(games, engine))
    model = train([r for r in rows if "2022-07" < r[0].day < START])
    return (
        [
            (g, {**predict(model, r, e), "Market": g.close})
            for g, r, e in rows
            if g.day >= START and g.close
        ],
        model,
        engine,
    )


def summary(label, rows):
    if not rows:
        raise ValueError("no test fixtures")
    for name in ("Elo", "DC", "Ensemble", "Market"):
        pairs = [(p[name], g.result) for g, p in rows]
        hits = sum(pick(p) == y for p, y in pairs)
        b = fmean(score(p, y) for p, y in pairs)
        loss = fmean(-log(p[y]) for p, y in pairs)
        draw = fmean((p[1] - (y == 1)) ** 2 for p, y in pairs)
        print(
            f"|{label}|{name}|{hits}/{len(rows)}|{hits/len(rows):.2%}|{b:.5f}|{loss:.5f}|{draw:.5f}|"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("--until", type=date.fromisoformat, default=date.today())
    parser.add_argument("--predict", nargs=3, metavar=("LEAGUE", "HOME", "AWAY"))
    args = parser.parse_args()
    if args.predict:
        league, h, a = args.predict
        if league not in LEAGUES:
            parser.error("unknown league")
        games = load_games(args.folder, league, args.until.isoformat())
        _, model, engine = run(games)
        if h == a or not {h, a} <= set(engine.records):
            parser.error("check team names")
        base = engine.predict(h, a)
        print(
            "Through",
            games[-1].day,
            predict(model, tuple(min(5, v) for v in base["goals"]), base["Elo"]),
        )
        return
    print(f"# Five-league replay through {args.until}\n")
    print(
        "|League|Model|Correct|Accuracy|Brier|Log loss|Draw Brier|\n|---|---|---:|---:|---:|---:|---:|"
    )
    all_rows = []
    updates = []
    for league in LEAGUES:
        games = load_games(args.folder, league, args.until.isoformat())
        rows, _, _ = run(games)
        missing = sum(g.day >= START and not g.close for g in games)
        updates.append(
            f"- {league} through {games[-1].day}, {missing} omitted for missing closing prices"
        )
        summary(league, rows)
        all_rows.extend(rows)
    summary("All", all_rows)
    print("\nCoverage by competition\n")
    print(*updates, sep="\n")
    lo, hi = interval([(g, {"Calibrated": p["Ensemble"]}) for g, p in all_rows])
    print(
        f"\nPaired weekly bootstrap 95% interval for ensemble minus market Brier [{lo:.5f}, {hi:.5f}]."
    )
    print(
        "Draws observed, expected and ranked first",
        sum(g.result == 1 for g, p in all_rows),
        round(sum(p["Ensemble"][1] for g, p in all_rows), 2),
        sum(pick(p["Ensemble"]) == 1 for g, p in all_rows),
    )


if __name__ == "__main__":
    main()
