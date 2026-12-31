import unittest
from types import SimpleNamespace
from dashboard import availability, lineup
from sporton import Calibration


class SportonTests(unittest.TestCase):
    def test_no_sample_preserves_probability(self):
        p = (0.4, 0.2, 0.4)
        for x, y in zip(Calibration([]).apply(p), p):
            self.assertAlmostEqual(x, y)

    def test_shrunk_draw(self):
        p = (0.4, 0.2, 0.4)
        calibrated = Calibration([(SimpleNamespace(result=1), p)] * 100).apply(p)
        self.assertAlmostEqual(calibrated[1], 0.6)
        self.assertAlmostEqual(sum(calibrated), 1)

    def test_incomplete_lineup(self):
        player = {"starter": True, "athlete": {"displayName": "Example"}}
        side = {"homeAway": "home", "roster": [player] * 10}
        self.assertEqual(lineup({"rosters": [side]}), {})
        side["roster"].append(player)
        self.assertEqual(len(lineup({"rosters": [side]})["home"]), 11)

    def test_availability(self):
        self.assertEqual(availability({}), {})
        report = {
            "id": "3",
            "injuries": [{"athlete": {"displayName": "A"}, "status": "Suspended"}],
        }
        self.assertIn("Suspended", availability({"injuries": [report]})["3"][0])
