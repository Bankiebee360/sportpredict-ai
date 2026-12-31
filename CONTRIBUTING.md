# Contributing to SportPredict AI

Run the sample and tests described in the README before changing a metric. For a bug, share your Python version, a minimal fictional CSV, expected output and actual output.

Good first contributions include a test for UTF-8 CSV files with a byte order mark and an optional per-outcome score breakdown. For a new metric, discuss the definition and output format in an issue first.

1. Create a branch from main.
2. Make one focused change and add a regression test or hand-calculated example.
3. Run `python3 -m unittest -v` and `python3 sportpredict.py sample.csv`.
4. Open a pull request with the motivation, test results and any output changes.

Use synthetic examples. Keep credentials, client information and restricted data out of issues, tests and commits.
