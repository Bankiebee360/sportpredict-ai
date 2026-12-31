"""Independent Poisson scorelines with discounted Gamma-Poisson team rates."""

from collections import defaultdict
from math import exp

from elo import Elo
from market import normalize
from sportpredict import OUTCOMES


def masses(rate):
    values = [exp(-rate)]
    while len(values) <= rate or values[-1] > 1e-13:
        values.append(values[-1] * rate / len(values))
    return normalize(values)


def scorelines(home, away):
    if not all(0 < rate < 50 for rate in (home, away)):
        raise ValueError("invalid goal rate")
    left, right = masses(home), masses(away)
    outcomes = [0.0, 0.0, 0.0]
    over = both = 0.0
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            p = a * b
            outcomes[0 if i > j else 2 if i < j else 1] += p
            over += p * (i + j > 2)
            both += p * (i > 0 and j > 0)
    return normalize(outcomes), over, both


class Engine:
    def __init__(self):
        self.elo = Elo(60, 100)
        self.records = defaultdict(lambda: [0.0, 0.0, 0.0])

    def rates(self, team):
        attack, defense, games = self.records[team]
        return (attack + 8.4) / (games + 6), (defense + 8.4) / (games + 6)

    def predict(self, home, away):
        a, b = self.rates(home)
        c, d = self.rates(away)
        goals = (1.55 * a * d / 1.4**2, 1.25 * c * b / 1.4**2)
        poisson, over, both = scorelines(*goals)
        elo = self.elo.predict(home, away)
        blend = tuple((p + q) / 2 for p, q in zip(poisson, elo))
        return {
            "Elo": elo,
            "Poisson": poisson,
            "Blend": blend,
            "goals": goals,
            "over_2.5": over,
            "both_score": both,
        }

    def learn(self, game):
        self.elo.learn(game.home, game.away, OUTCOMES[game.result])
        values = [0.4 * g + 0.6 * x for g, x in zip(game.goals, game.xg)]
        for i, team in enumerate((game.home, game.away)):
            a, b, n = self.records[team]
            self.records[team] = [
                0.94 * a + values[i],
                0.94 * b + values[1 - i],
                0.94 * n + 1,
            ]


def calibrate(p, power, draw):
    return normalize([p[0] ** power, draw * p[1] ** power, p[2] ** power])
