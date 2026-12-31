"""Reproduce the public Premier League benchmark from the bundled CSV."""
from collections import defaultdict
from statistics import fmean
from math import log

from elo import replay
from forecast import read_history
from sportpredict import OUTCOMES


def report(stream):
    groups = defaultdict(lambda: defaultdict(list))
    for day, fixture, result, forecasts in replay(read_history(stream)):
        if day < "2023-07-01":
            continue
        season = "2023/24" if day < "2024-07-01" else "2024/25"
        index = OUTCOMES.index(result)
        for name, probs in forecasts.items():
            hit = probs.index(max(probs)) == index
            brier = sum((p - (i == index)) ** 2 for i, p in enumerate(probs))
            loss = -log(probs[index]) if probs[index] else float("inf")
            for key in ("Combined", season):
                groups[key][name].append((hit, brier, loss))
    for key, scores in groups.items():
        print(f"## {key}\n")
        print("| Model | Correct | Accuracy | Brier | Log loss |")
        print("|---|---:|---:|---:|---:|")
        for name, rows in scores.items():
            hits, brier, loss = zip(*rows)
            print(f"| {name} | {sum(hits)}/{len(rows)} | {fmean(hits):.2%} | "
                  f"{fmean(brier):.5f} | {fmean(loss):.5f} |")
        print()


if __name__ == "__main__":
    with open("epl.csv", encoding="utf8") as stream:
        report(stream)
