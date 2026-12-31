from dataclasses import replace
from unittest import TestCase
from europe import dc, raw, run, predict
from goals import Engine, scorelines
from market import Game
from fetch_europe import sources

BASE = Game("2024-08-10", "A", "B", (2, 0), (2.0, 0.0), (), (0.5, 0.3, 0.2))


class EuropeTests(TestCase):
    def test_low_score_mass(self):
        h, d, a = dc(1.4, 0.9, -0.1)
        self.assertAlmostEqual(h + d + a, 1)
        self.assertGreater(d, scorelines(1.4, 0.9)[0][1])
        self.assertAlmostEqual(dc(0.9, 1.4, -0.1)[0], a)
        with self.assertRaises(ValueError):
            dc(2, 2, 0.5)

    def test_today_hidden(self):
        other = replace(BASE, away="C")
        changed = replace(BASE, goals=(0, 4), xg=(0.1, 4.0))
        self.assertEqual(
            list(raw([BASE, other], Engine()))[1],
            list(raw([changed, other], Engine()))[1],
        )

    def test_future_hidden_and_market_independent(self):
        later = replace(BASE, day="2026-08-11")
        history = [BASE, replace(BASE, day="2024-08-12", goals=(1, 1))]
        a, ma, _ = run(history + [later])
        b, mb, _ = run(history + [replace(later, close=(0.1, 0.1, 0.8), goals=(0, 3))])
        self.assertEqual(ma, mb)
        self.assertEqual(a[0][1]["Ensemble"], b[0][1]["Ensemble"])
        self.assertAlmostEqual(sum(a[0][1]["Ensemble"]), 1)
        self.assertFalse(run(history + [replace(later, close=())])[0])

    def test_draw_can_rank_first(self):
        p = predict((0, [1] * 5, [0] * 3), (1, 1), (0.4, 0.2, 0.4))["Ensemble"]
        self.assertGreater(p[1], p[0])

    def test_sources(self):
        self.assertEqual(len(dict(sources())), 30)
        self.assertEqual(len(dict(sources(True))), 40)
