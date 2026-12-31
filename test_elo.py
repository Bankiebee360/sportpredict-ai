import csv
import io
import unittest
from collections import Counter
from pathlib import Path

from elo import Elo, replay
from forecast import read_history
from sportpredict import evaluate


class EloTests(unittest.TestCase):
    def test_symmetry_and_advantage(self):
        neutral = Elo(0)
        self.assertAlmostEqual(neutral.predict("A", "B")[1], .25)
        self.assertGreater(Elo().predict("A", "B")[0], .375)
        neutral.learn("A", "B", "away")
        self.assertEqual(neutral.ratings["A"], 1488)
        self.assertEqual(neutral.ratings["B"], 1512)

    def test_form_window(self):
        model = Elo(60, 100)
        model.learn("A", "B", "home")
        for _ in range(5):
            model.learn("A", "B", "draw")
        self.assertEqual(model.form("A"), .5)
        self.assertEqual(model.form("B"), .5)

    def test_future_and_same_day(self):
        first = ("2024-01-01", "a", "A", "B", "home")
        other = ("2024-01-01", "b", "A", "C", "draw")
        later = ("2024-01-02", "c", "A", "B", "away")
        a = list(replay([later, first, other]))
        b = list(replay([first[:-1] + ("away",), other]))
        self.assertEqual(a[1][-1], b[1][-1])
        self.assertGreater(a[2][-1]["Home Elo"][0], a[0][-1]["Home Elo"][0])

    def test_snapshot_and_independent_scoring(self):
        with Path("epl.csv").open(encoding="utf8") as stream:
            matches = read_history(stream)
        self.assertEqual(Counter(m[1][:2] for m in matches),
                         dict.fromkeys(["21", "22", "23", "24"], 380))
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["fixture", "home", "draw", "away", "result"])
        hits = 0
        for day, fixture, result, models in replay(matches):
            if day < "2023-07-01":
                continue
            h, d, a = models["Home + form"]
            writer.writerow([fixture, h, d, a, result])
            hits += max(zip((h, d, a), ("home", "draw", "away")))[1] == result
        output.seek(0)
        stats = evaluate(output)
        self.assertEqual((stats["fixtures"], hits), (760, 419))
        self.assertAlmostEqual(stats["brier"], .57396, places=5)
