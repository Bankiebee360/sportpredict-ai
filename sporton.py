"""Sporton AI. League-specific calibration on a separate chronological window."""

from collections import defaultdict
from statistics import fmean
from europe import START, Engine, raw, train, predict, score, pick

CAL = "2025-07-01"


class Calibration:
    def __init__(self, rows):
        # Shrink each residual towards zero with 100 equivalent prior games.
        self.errors = defaultdict(list)
        for g, p in rows:
            d, w = self.parts(p)
            self.errors["draw", int(d * 10)].append((g.result == 1) - d)
            if g.result != 1:
                self.errors["home", int(w * 5)].append((g.result == 0) - w)

    @staticmethod
    def parts(p):
        return p[1], p[0] / (p[0] + p[2])

    def adjust(self, key, v, bins):
        errors = self.errors.get((key, int(v * bins)), [])
        return max(0.001, min(0.999, v + sum(errors) / (100 + len(errors))))

    def apply(self, p):
        d, w = self.parts(p)
        d = self.adjust("draw", d, 10)
        w = self.adjust("home", w, 5)
        return ((1 - d) * w, d, (1 - d) * (1 - w))


def analyse(games):
    engine = Engine()
    rows = list(raw(games, engine))
    model = train([r for r in rows if "2022-07" < r[0].day < CAL])
    original = train([r for r in rows if "2022-07" < r[0].day < START])

    def base(r, e):
        return predict(model, r, e)["Ensemble"]

    calibration = Calibration(
        [(g, base(r, e)) for g, r, e in rows if CAL <= g.day < START]
    )
    results = []
    for g, r, e in rows:
        if g.day >= START and g.close:
            results.append(
                (
                    g,
                    calibration.apply(base(r, e)),
                    predict(original, r, e)["Ensemble"],
                    g.close,
                )
            )

    def forecast(home, away):
        if home == away or not {home, away} <= set(engine.records):
            raise ValueError("Unknown or duplicate club")
        data = engine.predict(home, away)
        return calibration.apply(
            base(tuple(min(5, v) for v in data["goals"]), data["Elo"])
        )

    return results, forecast


def metrics(rows):
    return [
        dict(
            n=len(rows),
            correct=sum(pick(row[i]) == row[0].result for row in rows),
            brier=fmean(score(row[i], row[0].result) for row in rows),
            draw=fmean((row[i][1] - (row[0].result == 1)) ** 2 for row in rows),
            expected=sum(row[i][1] for row in rows),
            actual=sum(row[0].result == 1 for row in rows),
            first=sum(pick(row[i]) == 1 for row in rows),
        )
        for i in (1, 2, 3)
    ]
