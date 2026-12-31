import unittest
from io import StringIO

from sportpredict import evaluate

HEADER = "fixture,home,draw,away,result\n"


class EvaluationTests(unittest.TestCase):
    def test_exact_scores(self):
        for row, expected in [
            ("a,1,0,0,home", 0), ("a,0,1,0,draw", 0),
            ("a,0,0,1,away", 0), ("a,1,0,0,away", 2),
            ("a,.7,.2,.1,home", .14),
        ]:
            with self.subTest(row=row):
                self.assertEqual(evaluate(StringIO(HEADER + row))["brier"], expected)

    def test_uniform(self):
        stats = evaluate(StringIO(HEADER + "a," + "0.3333333333333333," * 3 + "draw"))
        self.assertEqual(stats["skill_vs_uniform"], 0)

    def test_average(self):
        stats = evaluate(StringIO(HEADER + "a,1,0,0,home\nb,1,0,0,away"))
        self.assertEqual(stats["fixtures"], 2)
        self.assertEqual(stats["brier"], 1)
        self.assertEqual(stats["skill_vs_uniform"], -.5)

    def test_invalid_rows(self):
        for row in ["", "a,1,0,0,home\na,0,1,0,draw", ",1,0,0,home",
                    "a,1,0,0,unknown", "a,1,0,home", "a,1,0,0,home,x",
                    "a,NaN,0,0,draw", "a,inf,0,0,draw", "a,x,0,0,away",
                    "a,-1,1,1,away", "a,.5,.1,.1,home"]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                evaluate(StringIO(HEADER + row))

    def test_invalid_header(self):
        with self.assertRaisesRegex(ValueError, "header"):
            evaluate(StringIO("home,draw,away,result\n"))
