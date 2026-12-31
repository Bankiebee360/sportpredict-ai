"""Download public inputs on explicit request and verify exact snapshot hashes."""

from pathlib import Path
import hashlib
import sys
from urllib.request import urlopen


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for line in Path(__file__).with_name("sources.sha256").read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        if name.startswith("x"):
            url = f"https://www.xgtables.io/history/epl/{name[1:5]}/fixtures.csv"
        else:
            url = f"https://www.football-data.co.uk/mmz4281/{name[:4]}/E0.csv"
        if path.exists():
            data = path.read_bytes()
        else:
            with urlopen(url, timeout=45) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Snapshot changed at {url}. Review before re-running.")
        if not path.exists():
            path.write_bytes(data)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
