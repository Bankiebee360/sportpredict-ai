# Contributing to SportON AI

A small example that a reader can reproduce is as useful as a code change. Start with [open issues](https://github.com/Bankiebee360/sportpredict-ai/issues). Check for an existing pull request or comment before starting. If you get stuck, post the command, expected result and where it failed.

## Your first pull request

1. Fork the public repository. Clone your fork, enter the project directory and create a branch with `git switch -c docs/replay-example` or another descriptive name.
2. Run the checks below before editing. Use Python 3.10 or later and the standard library. On Windows use `py -3` in place of `python3`.
3. Make one focused change. For documentation, run the example exactly as written. For a bug, include a test that fails before the fix and passes after it.
4. Run the checks again. Inspect `git status --short` and `git diff`. Stage only the intended files, commit, then run `git push -u origin HEAD`.
5. Open a pull request against this repository’s main branch. Link the issue and include the commands and results. Explain any changes to the public output.

## Offline checks

```sh
python3 -m unittest -v
python3 sportpredict.py sample.csv
python3 forecast.py history.csv --predict North South
```

The sample has three fixtures and a Brier score of 0.518333. North at home against South should give approximately 44.44%, 22.22% and 33.33% in home, draw and away order.

## Where to work

| Area | Implementation | Tests |
|---|---|---|
| CSV validation and scoring | sportpredict.py | test_sportpredict.py |
| Chronological replay | forecast.py | test_forecast.py |
| Team ratings | elo.py | test_elo.py |
| Market comparison | market.py | test_market.py |
| Five-league analysis | europe.py | test_europe.py |
| Match centre | sporton.py and dashboard.py | test_sporton.py |

## Reporting a problem

[Open an issue](https://github.com/Bankiebee360/sportpredict-ai/issues/new) with your OS, Python version, command, smallest fictional input, expected output and actual output. Remove personal details, credentials and restricted data. Keep downloaded datasets and generated dashboards out of commits.

For changes to forecasting, explain the fit and evaluation dates. Preserve the rule that same-day results cannot inform another forecast for that date. Compare models on identical fixtures and report sample size, baseline and limitations. Discuss new metrics and output formats before implementation.
