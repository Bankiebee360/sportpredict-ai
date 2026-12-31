"""Three-way Davidson probabilities and online Elo updates."""
from collections import defaultdict, deque
from itertools import groupby
from statistics import fmean

from forecast import FormModel
from sportpredict import OUTCOMES


class Elo:
    def __init__(self, advantage=60, form_weight=0):
        self.ratings = defaultdict(lambda: 1500.0)
        self.recent = defaultdict(lambda: deque(maxlen=5))
        self.advantage = advantage
        self.form_weight = form_weight

    def form(self, team):
        return fmean(self.recent[team]) if self.recent[team] else .5

    def predict(self, home, away):
        gap = self.ratings[home] - self.ratings[away] + self.advantage
        gap += self.form_weight * (self.form(home) - self.form(away))
        odds = 10 ** (gap / 400)
        draw = (2 / 3) * odds ** .5
        total = odds + draw + 1
        return (odds / total, draw / total, 1 / total)

    def learn(self, home, away, result):
        win, draw, _ = self.predict(home, away)
        score = (1, .5, 0)[OUTCOMES.index(result)]
        change = 24 * (score - win - .5 * draw)
        self.ratings[home] += change
        self.ratings[away] -= change
        self.recent[home].append(score)
        self.recent[away].append(1 - score)


def replay(matches):
    models = {"Original": FormModel(), "Neutral Elo": Elo(0),
              "Home Elo": Elo(), "Home + form": Elo(60, 100)}
    counts = [1, 1, 1]
    for _, group in groupby(sorted(matches), key=lambda row: row[0]):
        batch = list(group)
        for date, fixture, home, away, result in batch:
            forecasts = {"Always home": (1, 0, 0),
                         "League rates": tuple(n / sum(counts) for n in counts)}
            for name, model in models.items():
                forecasts[name] = model.predict(home, away)
            yield date, fixture, result, forecasts
        for _, _, home, away, result in batch:
            counts[OUTCOMES.index(result)] += 1
            for model in models.values():
                model.learn(home, away, result)
    return models


if __name__ == "__main__":
    import argparse
    import json
    from forecast import read_history

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history")
    parser.add_argument("home")
    parser.add_argument("away")
    args = parser.parse_args()
    with open(args.history, encoding="utf-8-sig", newline="") as stream:
        matches = read_history(stream)
    teams = {team for row in matches for team in row[2:4]}
    if args.home == args.away or not {args.home, args.away} <= teams:
        parser.error("use two distinct team names from the history file")
    model = Elo(60, 100)
    for _, _, home, away, result in matches:
        model.learn(home, away, result)
    print(json.dumps(dict(zip(OUTCOMES, model.predict(args.home, args.away))), indent=2))
