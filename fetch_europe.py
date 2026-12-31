"""Download public snapshots to a local data folder."""

import argparse
import hashlib
import time
from pathlib import Path
from urllib.request import urlopen
from europe import LEAGUES


def sources(players=False):
    for code, slug in LEAGUES.items():
        for y in range(21, 27):
            season = f"{y}{y+1}"
            yield f"{season}_{code}.csv", f"https://www.football-data.co.uk/mmz4281/{season}/{code}.csv"
        if players:
            for kind in ("fixtures", "appearances"):
                yield f"{slug}_2025_{kind}.csv", f"https://www.xgtables.io/history/{slug}/2025/{kind}.csv"


def fetch(folder, players=False, refresh=False):
    folder.mkdir(exist_ok=True, parents=True)
    for name, url in sources(players):
        path = folder / name
        if not path.exists() or (refresh and name.startswith("2627_")):
            for attempt in range(3):
                try:
                    with urlopen(url, timeout=45) as response:
                        data = response.read()
                    if len(data.splitlines()) < 2 or b"," not in data.splitlines()[0]:
                        raise ValueError(f"Invalid CSV from {url}")
                    break
                except (OSError, ValueError):
                    if attempt == 2:
                        raise
                    time.sleep(2**attempt)
            tmp = path.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(path)
        print(hashlib.sha256(path.read_bytes()).hexdigest(), name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--players", action="store_true")
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    fetch(args.folder, args.players, args.refresh)
