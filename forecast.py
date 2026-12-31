"""Forecast from completed results or replay matches in chronological order."""
import argparse
import csv
import json
import sys
from collections import Counter
from datetime import date
from itertools import groupby

from sportpredict import OUTCOMES

FIELDS = ("date", "fixture", "home", "away", "result")


def read_history(stream):
    rows = csv.DictReader(stream, strict=True)
    if tuple(rows.fieldnames or ()) != FIELDS:
        raise ValueError("expected header " + ",".join(FIELDS))
    seen = set()
    matches = []
    for row in rows:
        where = f"line {rows.line_num}"
        if None in row or not all(v and v.strip() for v in row.values()):
            raise ValueError(f"{where}: expected five nonempty fields")
        day, fixture, home, away, result = (row[k].strip() for k in FIELDS)
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError(f"{where}: expected YYYY-MM-DD")
        if fixture in seen or home == away or result not in OUTCOMES:
            raise ValueError(f"{where}: duplicate fixture, identical teams or invalid result")
        seen.add(fixture)
        matches.append((day, fixture, home, away, result))
    if not matches:
        raise ValueError("no completed fixtures")
    return sorted(matches)


class FormModel:
    """Pool each team's win/draw/loss record from the home team's perspective."""

    def __init__(self):
        self.records = Counter()

    def predict(self, home, away):
        if not home or not away or home == away:
            raise ValueError("provide two distinct teams")
        counts = [1 + self.records[home, i] + self.records[away, 2 - i]
                  for i in range(3)]
        total = sum(counts)
        return [count / total for count in counts]

    def learn(self, home, away, result):
        index = OUTCOMES.index(result)
        self.records[home, index] += 1
        self.records[away, 2 - index] += 1


def replay(stream, output=None):
    model = FormModel()
    matches = read_history(stream)
    if output is not None:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("fixture", *OUTCOMES, "result"))
    for _, group in groupby(matches, key=lambda match: match[0]):
        batch = list(group)
        # Predict the whole day before exposing any results from that day.
        if output is not None:
            for _, fixture, home, away, result in batch:
                writer.writerow((fixture, *model.predict(home, away), result))
        for _, _, home, away, result in batch:
            model.learn(home, away, result)
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history")
    parser.add_argument("--predict", nargs=2, metavar=("HOME", "AWAY"))
    args = parser.parse_args()
    try:
        with open(args.history, encoding="utf-8-sig", newline="") as stream:
            model = replay(stream, None if args.predict else sys.stdout)
        if args.predict:
            probs = model.predict(*(team.strip() for team in args.predict))
            print(json.dumps(dict(zip(OUTCOMES, probs)), indent=2))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
