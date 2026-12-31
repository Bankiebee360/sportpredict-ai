import unittest
from dataclasses import replace
from math import exp

from goals import Engine, scorelines, calibrate
from market import Game, market
from validate import evaluate, walk, forecast, interval

P = (0.4, 0.3, 0.3)
GAME = Game("2024-08-01", "A", "B", (2, 1), (1.1, 0.5), P, P)


class MarketTests(unittest.TestCase):
    def test_margin(self):
        self.assertEqual(market(dict(H=2, D=4, A=4), ""), (0.5, 0.25, 0.25))
        self.assertAlmostEqual(sum(market(dict(H=2, D=3, A=4), "")), 1)
        for value in (0, 1, "nan", "inf"):
            with self.assertRaises(ValueError):
                market(dict(H=value, D=3, A=4), "")

    def test_independent_poisson(self):
        probs, over, both = scorelines(1, 1)
        self.assertAlmostEqual(probs[0], probs[2])
        self.assertAlmostEqual(sum(probs), 1)
        self.assertAlmostEqual(over, 1 - 5 * exp(-2))
        self.assertAlmostEqual(both, (1 - exp(-1)) ** 2)
        self.assertGreater(scorelines(0.3, 0.3)[0][1], 0.5)

    def test_prior(self):
        model = Engine()
        self.assertAlmostEqual(model.rates("A")[0], 1.4)
        model.learn(GAME)
        self.assertAlmostEqual(model.rates("A")[0], (8.4 + 0.8 + 0.66) / 7)

    def test_leakage(self):
        second = replace(GAME, away="C")
        changed = replace(GAME, xg=(0, 4), goals=(0, 5), close=(0.1, 0.1, 0.8))
        self.assertEqual(
            [p for _, p in walk([GAME, second])],
            [p for _, p in walk([changed, second])],
        )
        tomorrow = replace(second, day="2024-08-02")
        self.assertNotEqual(
            list(walk([GAME, tomorrow]))[-1][1], list(walk([changed, tomorrow]))[-1][1]
        )

    def test_holdout_excluded_from_fit(self):
        later = replace(GAME, day="2025-08-01")
        a = evaluate([GAME, later])[1]
        b = evaluate([GAME, replace(later, goals=(0, 0))])[1]
        self.assertEqual(a["development"], b["development"])
        self.assertEqual(a["params"], b["params"])
        self.assertAlmostEqual(sum(calibrate(P, 1.3, 1.3)), 1)

    def test_tied_market(self):
        self.assertEqual(interval([(GAME, {"Calibrated": P})], 100), (0, 0))

    def test_forecast(self):
        self.assertAlmostEqual(sum(forecast([GAME], "A", "B")["Calibrated"]), 1)
        with self.assertRaises(ValueError):
            forecast([GAME], "A", "Unknown")
