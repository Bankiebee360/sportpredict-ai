import csv
import unittest
from io import StringIO

from forecast import FormModel, replay
from sportpredict import evaluate

HEADER = "date,fixture,home,away,result\n"
FIRST = "2026-01-01,a,A,B,home\n"
SECOND = "2026-01-02,b,A,C,draw\n"


def predictions(rows):
    output = StringIO()
    replay(StringIO(HEADER + rows), output)
    return [row[1:4] for row in list(csv.reader(StringIO(output.getvalue())))[1:]]


class ForecastTests(unittest.TestCase):
    def test_new_teams(self):
        self.assertEqual(FormModel().predict("A", "B"), [1 / 3] * 3)

    def test_reverse_teams(self):
        model = replay(StringIO(HEADER + FIRST))
        self.assertEqual(model.predict("B", "A"), [.2, .2, .6])

    def test_same_day(self):
        same = SECOND.replace("01-02", "01-01")
        self.assertEqual(predictions(FIRST + same)[1], predictions(same)[0])

    def test_order_and_future_results(self):
        expected = predictions(FIRST + SECOND)
        self.assertEqual(predictions(SECOND + FIRST), expected)
        self.assertEqual(predictions(FIRST + SECOND.replace("draw", "away")), expected)
        self.assertEqual(list(map(float, expected[1])), [.5, .25, .25])

    def test_invalid_history(self):
        for rows in ["", FIRST * 2, FIRST.replace(",B,", ",A,"),
                     FIRST.replace("home", "pending"), FIRST.replace("01-01", "02-30"),
                     FIRST.replace(",A,", ",,"), FIRST.rstrip() + ",extra"]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                predictions(rows)

    def test_score_replay(self):
        output = StringIO()
        replay(StringIO(HEADER + FIRST + SECOND), output)
        output.seek(0)
        self.assertEqual(evaluate(output)["brier"], round((2 / 3 + .875) / 2, 6))
