"""Evaluate three-way sports forecasts with the multiclass Brier score."""
import argparse
import csv
import json
import math
from statistics import fmean

OUTCOMES = ("home", "draw", "away")
FIELDS = ("fixture", *OUTCOMES, "result")


def evaluate(stream):
    """Read a CSV text stream. Lower Brier scores are better."""
    rows = csv.DictReader(stream, strict=True)
    if tuple(rows.fieldnames or ()) != FIELDS:
        raise ValueError("expected header " + ",".join(FIELDS))
    seen = set()
    scores = []
    for row in rows:
        where = f"line {rows.line_num}"
        if None in row or None in row.values():
            raise ValueError(f"{where}: expected five fields")
        fixture = row["fixture"].strip()
        if not fixture or fixture in seen:
            raise ValueError(f"{where}: missing or duplicate fixture")
        seen.add(fixture)
        result = row["result"].strip()
        if result not in OUTCOMES:
            raise ValueError(f"{where}: result must be home, draw or away")
        try:
            probs = [float(row[key]) for key in OUTCOMES]
        except ValueError as error:
            raise ValueError(f"{where}: expected numeric probabilities") from error
        if not all(0 <= p <= 1 for p in probs):
            raise ValueError(f"{where}: probabilities must be between 0 and 1")
        if not math.isclose(sum(probs), 1, abs_tol=1e-6):
            raise ValueError(f"{where}: probabilities must sum to 1")
        scores.append(sum((p - (key == result)) ** 2
                          for key, p in zip(OUTCOMES, probs)))
    if not scores:
        raise ValueError("no completed fixtures")
    score = fmean(scores)
    baseline = 2 / 3
    return {"fixtures": len(scores), "brier": round(score, 6),
            "uniform_brier": round(baseline, 6),
            "skill_vs_uniform": round(1 - score / baseline, 6)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            print(json.dumps(evaluate(stream), indent=2))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
