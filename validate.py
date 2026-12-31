"""Walk-forward evaluation with a frozen season boundary."""

import argparse
from math import sqrt
import csv
import json
import random
from collections import defaultdict
from itertools import groupby, product
from math import log
from statistics import fmean

from goals import Engine, calibrate
from market import load

GRID = list(product((0.85, 1.0, 1.15, 1.3), (0.85, 1.0, 1.15, 1.3)))
MODELS = ("Elo", "Poisson", "Blend", "Calibrated", "Early", "Closing")


def pick(p):
    return p.index(max(p))


def score(p, y):
    return sum((v - (j == y)) ** 2 for j, v in enumerate(p))


def walk(games):
    engine = Engine()
    for day, group in groupby(sorted(games, key=lambda g: g.day), key=lambda g: g.day):
        batch = list(group)
        for game in batch:
            yield game, engine.predict(game.home, game.away)
        for game in batch:
            engine.learn(game)


def fit(rows):
    losses = {
        params: fmean(score(calibrate(p["Blend"], *params), g.result) for g, p in rows)
        for params in GRID
    }
    return min(losses, key=losses.get), losses


def reliability(rows, outcome):
    bins = defaultdict(list)
    for g, p in rows:
        prob = p["Calibrated"][outcome]
        bins[int(prob * 10)].append((prob, g.result == outcome))
    report = []
    for k, pairs in sorted(bins.items()):
        forecast, observed = map(fmean, zip(*pairs))
        # Wilson interval for observed frequency (descriptive, independent trials).
        n = len(pairs)
        z = 1.96
        center = (observed + z * z / (2 * n)) / (1 + z * z / n)
        width = (
            z
            * sqrt(observed * (1 - observed) / n + z * z / (4 * n * n))
            / (1 + z * z / n)
        )
        report.append(
            [
                k * 10,
                len(pairs),
                round(forecast, 4),
                round(observed, 4),
                round(center - width, 4),
                round(center + width, 4),
                "Insufficient evidence" if len(pairs) < 30 else "",
            ]
        )
    return report


def interval(rows, repeats=10000):
    # Paired Monte Carlo bootstrap. Preserve all matches within each calendar week.
    from datetime import date

    blocks = defaultdict(list)
    for g, p in rows:
        blocks[date.fromisoformat(g.day).isocalendar()[:2]].append(
            score(p["Calibrated"], g.result) - score(g.close, g.result)
        )
    groups = [(sum(v), len(v)) for v in blocks.values()]
    rng = random.Random(303)
    samples = []
    for _ in range(repeats):
        sums, counts = zip(*rng.choices(groups, k=len(groups)))
        samples.append(sum(sums) / sum(counts))
    samples.sort()
    return samples[int(0.025 * repeats)], samples[int(0.975 * repeats)]


def evaluate(games):
    rows = list(walk(games))
    dev = [(g, p) for g, p in rows if "2023-07" < g.day < "2025-07"]
    test = [(g, p) for g, p in rows if g.day > "2025-07"]
    params, losses = fit(dev)
    for g, p in test:
        p.update(
            Calibrated=calibrate(p["Blend"], *params), Early=g.early, Closing=g.close
        )
    metrics = {}
    for name in MODELS:
        pairs = [(p[name], g.result) for g, p in test]
        metrics[name] = [
            sum(pick(p) == y for p, y in pairs),
            fmean(score(p, y) for p, y in pairs),
            fmean(-log(p[y]) for p, y in pairs),
        ]
    lo, hi = interval(test)
    # Directional price movement on each top pick. No execution assumed.
    moves = []
    for g, p in test:
        i = pick(p["Calibrated"])
        moves.append(g.close[i] - g.early[i])
    secondary = {}
    for key, actual in (
        ("both_score", lambda g: min(g.goals) > 0),
        ("over_2.5", lambda g: sum(g.goals) > 2),
    ):
        secondary[key] = dict(
            correct=sum((p[key] >= 0.5) == actual(g) for g, p in test),
            brier=fmean((p[key] - actual(g)) ** 2 for g, p in test),
        )
    dev_gap = losses[(1.0, 1.0)] - losses[params]
    test_gap = metrics["Blend"][1] - metrics["Calibrated"][1]
    return test, dict(
        n=len(test),
        params=params,
        metrics=metrics,
        interval=[lo, hi],
        verdict=(
            "Insufficient evidence"
            if lo <= 0 <= hi
            else "Closing market ahead" if lo > 0 else "Model ahead"
        ),
        clv_probability=fmean(moves),
        secondary=secondary,
        brier_skill=1 - metrics["Calibrated"][1] / metrics["Closing"][1],
        draw_expected=sum(p["Calibrated"][1] for g, p in test),
        draw_actual=sum(g.result == 1 for g, p in test),
        draw_picks=sum(pick(p["Calibrated"]) == 1 for g, p in test),
        calibration_gain=[dev_gap, test_gap],
        possible_overfit=dev_gap > 0 and test_gap < 0,
        development={str(k): v for k, v in losses.items()},
        bins={k: reliability(test, i) for i, k in enumerate("HDA")},
    )


def forecast(games, home, away):
    teams = {t for g in games for t in (g.home, g.away)}
    if home == away or not {home, away} <= teams:
        raise ValueError("Use two distinct Football-Data team names")
    engine = Engine()
    for g in sorted(games, key=lambda g: g.day):
        engine.learn(g)
    pred = engine.predict(home, away)
    pred["Calibrated"] = calibrate(pred["Blend"], 1.3, 1.3)
    pred["history_through"] = max(g.day for g in games)
    pred["warning"] = "Historical snapshot only"
    return pred


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("--log")
    parser.add_argument("--predict", nargs=2)
    args = parser.parse_args()
    if args.predict:
        print(json.dumps(forecast(load(args.folder), *args.predict), indent=2))
        raise SystemExit
    test, report = evaluate(load(args.folder))
    if args.log:
        with open(args.log, "w", newline="", encoding="utf8") as stream:
            writer = csv.writer(stream)
            writer.writerow(
                [
                    "date",
                    "home",
                    "away",
                    "p_home",
                    "p_draw",
                    "p_away",
                    "over_2.5",
                    "both_score",
                    "result",
                ]
            )
            for game, pred in test:
                writer.writerow(
                    [
                        game.day,
                        game.home,
                        game.away,
                        *pred["Calibrated"],
                        pred["over_2.5"],
                        pred["both_score"],
                        "HDA"[game.result],
                    ]
                )
    print(json.dumps(report, indent=2))
