# SportON AI

**How good were your football probabilities?** Score home, draw and away forecasts, replay historical matches one day at a time, or build a five-league match dashboard. The public Python toolkit works independently of the hosted site. Its original SportPredict repository name and commands still work.

[Release notes](CHANGELOG.md) · [Contribute](CONTRIBUTING.md) · [MIT license](LICENSE)

## First run

Use Python 3.10 or newer. Download and extract the [source ZIP](https://github.com/Bankiebee360/sportpredict-ai/archive/refs/heads/main.zip) or run the following commands with Git.

```sh
git clone https://github.com/Bankiebee360/sportpredict-ai.git
cd sportpredict-ai
```

From the folder containing `sample.csv`, run the following offline checks. On Windows, replace `python3` with `py -3`. No API key or package installation is needed.

```sh
python3 sportpredict.py sample.csv
python3 -m unittest
```

The three fictional fixtures produce this JSON.

    {
      "fixtures": 3,
      "brier": 0.518333,
      "uniform_brier": 0.666667,
      "skill_vs_uniform": 0.2225
    }

The sample demonstrates the arithmetic. It provides no evidence of real model performance.

## Choose a task

| Goal | Start here | Data needed |
|---|---|---|
| Score probabilities | [CSV format](#evaluate-your-own-forecasts) | Completed fixtures |
| Recreate historical predictions | [Replay guide](#forecast-and-backtest) | Bundled fictional history |
| Compare a model with a baseline | [Premier League benchmark](#premier-league-benchmark) | Bundled results |
| Compare forecasts with bookmaker probabilities | [2025/26 study](MARKET.md) and [five-league guide](EUROPE_GUIDE.md) | Separate downloads |
| Build a portable dashboard | [Match centre](SPORTON.md) | Internet access and current match data |

**What the evidence shows.** In the [764-match comparison](SPORTON.md#calibration-check), SportON 0.5 scored 0.57787 against 0.56980 for the closing market. Lower Brier scores are better. The market performed better on these matches. The [earlier results](EUROPE.md) use the same evaluation fixtures.

## Help improve the toolkit

Try a [spreadsheet compatibility test](https://github.com/Bankiebee360/sportpredict-ai/issues/6) or [write a postponed-match example](https://github.com/Bankiebee360/sportpredict-ai/issues/7). Check the issue status before starting. See [open starter tasks](https://github.com/Bankiebee360/sportpredict-ai/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) and the [contribution guide](CONTRIBUTING.md).

## Evaluate your own forecasts

Save one row per completed match in a UTF-8 CSV with this exact header.

    fixture,home,draw,away,result
    match-001,0.70,0.20,0.10,home

Use unique fixture IDs and probabilities from 0 to 1 summing to 1 within 0.000001. Use home, draw or away for the result. Record probabilities before kickoff and use a consistent settlement rule such as the end of regulation time. Keep postponed fixtures out until completed.

Run `python3 sportpredict.py matches.csv`. Invalid input stops the calculation so a partial dataset cannot silently change the score.

## Read the results

For each match, subtract the actual outcome vector from the probability vector, square each difference and sum all three. The example above scores 0.09 + 0.04 + 0.01 = 0.14. The reported Brier score averages these sums across matches, from 0 (perfect) to 2 (certain and wrong).

Equal probabilities always score 2/3. Skill is 1 minus the model score divided by that baseline. Positive values beat equal probabilities. A score of 0.2225 means 22.25% lower mean squared error on this sample, not a win rate.

Compare models on identical held-out fixtures. Equal probabilities are a simple benchmark. For stronger comparisons, estimate league outcome frequencies using earlier matches only.

## Forecast and backtest

Use a separate history file for each competition. See [history.csv](history.csv) for six fictional matches. Use ISO dates (YYYY-MM-DD), unique fixture IDs, consistent case-sensitive team names and completed results only.

    python3 forecast.py history.csv --predict North South

For a future fixture, include only data available before kickoff. The example returns home 44.44%, draw 22.22%, away 33.33%. These are estimates from a simple statistical baseline.

To replay historical matches and score the resulting forecasts, run

    python3 forecast.py history.csv > predictions.csv
    python3 sportpredict.py predictions.csv

The replay sorts the input, predicts all fixtures on one date, then learns that day's results. It includes cold starts. Each outcome starts with one pseudo-count. Add home-team wins and away-team losses to the home count, both teams' draws to the draw count, and home-team losses and away-team wins to the away count. Divide by the total. Two unseen teams start at equal probabilities.

The model counts previous head-to-head games once per team. It does not adjust for venue, opponent strength, injuries or recency. On the fictional history it scores 0.700045 versus 0.666667 for equal probabilities (lower is better). No real-world advantage has been demonstrated.

## Premier League benchmark

[Read the results and limitations](REPORT.md) for 760 out-of-sample forecasts after 760 warm-up matches. The repository includes four complete Premier League seasons from OpenFootball.

    python3 benchmark.py
    python3 elo.py epl.csv "Arsenal FC" "Liverpool FC"

The second command estimates a hypothetical match using history through May 2025. Supply your own completed history for later forecasts. The Elo model gives probabilities for three outcomes but never ranks draws first.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Cannot open sample.csv | Run the command from the extracted repository folder. |
| Expected header | Export a comma-separated UTF-8 file with the five columns in the exact order above. |
| Probabilities must sum to 1 | Use fractions such as 0.70 and keep enough decimal places. Three values of 0.33 total only 0.99. |
| Missing or duplicate fixture | Use one stable, nonempty ID per match. Score different models in separate files. |
| Dashboard looks outdated | Rebuild the HTML with refreshed data. Downloaded snapshots stay fixed. |

## License

[MIT](LICENSE). This repository covers the standalone toolkit only.
