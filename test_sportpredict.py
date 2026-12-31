import json
import subprocess
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path

from sportpredict import evaluate

HEADER = "fixture,home,draw,away,result\n"


class EvaluationTests(unittest.TestCase):
    def test_cli_accepts_utf8_with_or_without_bom(self):
        script = Path(__file__).with_name("sportpredict.py")
        fixture = HEADER + "a,0.7,0.2,0.1,home\n"
        reports = []
        with tempfile.TemporaryDirectory() as directory:
            for encoding in ("utf-8", "utf-8-sig"):
                path = Path(directory) / f"{encoding}.csv"
                path.write_text(fixture, encoding=encoding)
                result = subprocess.run(
                    [sys.executable, script, path], capture_output=True, text=True
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                reports.append(json.loads(result.stdout))
        self.assertEqual(reports[0], reports[1])
        self.assertEqual(reports[0]["brier"], 0.14)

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
