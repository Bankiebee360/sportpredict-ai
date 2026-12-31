"""Convert four OpenFootball en.1.json files named YYYY-YY.json to CSV."""
import csv
import json
import sys
from pathlib import Path


def convert(folder, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["date", "fixture", "home", "away", "result"])
    for start in range(21, 25):
        path = Path(folder) / f"20{start}-{start+1}.json"
        games = json.loads(path.read_text(encoding="utf8"))["matches"]
        teams = {g["team1"] for g in games}
        pairs = {(g["team1"], g["team2"]) for g in games}
        if len(teams) != 20 or len(games) != 380 or pairs != {
                (a, b) for a in teams for b in teams if a != b}:
            raise ValueError(f"Incomplete schedule in {path}")
        for i, g in enumerate(sorted(games, key=lambda x: (x["date"], x["team1"]))):
            a, b = g["score"]["ft"]
            if any(type(n) is not int or n < 0 for n in (a, b)):
                raise ValueError(f"Invalid score in {path}")
            result = "home" if a > b else "away" if a < b else "draw"
            writer.writerow([g["date"], f"{start}-{i+1}", g["team1"], g["team2"], result])


if __name__ == "__main__":
    convert(sys.argv[1], sys.stdout)
