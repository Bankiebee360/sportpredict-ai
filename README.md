# Sporton AI

## [Sporton AI 0.5.0 · Match centre](SPORTON.md)

Generate a portable football dashboard with five-league performance history, upcoming fixtures, probability estimates and squad reports. The repository URL and older command names remain compatible. Earlier reports use the original SportPredict AI name.

## [v0.4.0 · Five-league forecasts](EUROPE_GUIDE.md)

[Read the 2026/27 results](EUROPE.md). The closing market led on probability quality. Includes a separate historical player report and weekly monitoring.

## v0.3.0 · [2025/26 market evaluation](MARKET.md)

Compare Elo, Poisson and calibrated forecasts with historical market probabilities. The calibrated model scored 190/380 correct, with a worse Brier score than closing odds. The new study requires separate data downloads. The original bundled benchmark below still runs offline.

How well did your match probabilities hold up after the final whistle? This Python toolkit evaluates forecasts for sports with three possible results. It runs offline with no dependencies beyond Python 3.10 or newer. It runs independently of the hosted app.

## Premier League benchmark

[Read the results and limitations](REPORT.md) for 760 out-of-sample forecasts after 760 warm-up matches. The repository includes four complete Premier League seasons from OpenFootball.

    python3 benchmark.py
    python3 elo.py epl.csv "Arsenal FC" "Liverpool FC"

The second command estimates a hypothetical match using history through May 2025. Supply your own completed history for later forecasts. The Elo model gives probabilities for three outcomes but never ranks draws first.

## Try it

From the repository root, run

    python3 sportpredict.py sample.csv

The three fictional fixtures produce this JSON.

    {
      "fixtures": 3,
      "brier": 0.518333,
      "uniform_brier": 0.666667,
      "skill_vs_uniform": 0.2225
    }

The sample demonstrates the arithmetic. It provides no evidence of real model performance.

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

## Development

Run `python3 -m unittest -v`. See [CONTRIBUTING.md](CONTRIBUTING.md) for suggested improvements and the review process.

## Forecast and backtest

Use a separate history file for each competition. See [history.csv](history.csv) for six fictional matches. Use ISO dates (YYYY-MM-DD), unique fixture IDs, consistent case-sensitive team names and completed results only.

    python3 forecast.py history.csv --predict North South

For a future fixture, include only data available before kickoff. The example returns home 44.44%, draw 22.22%, away 33.33%. These are estimates from a simple statistical baseline.

To replay historical matches and score the resulting forecasts, run

    python3 forecast.py history.csv > predictions.csv
    python3 sportpredict.py predictions.csv

The replay sorts the input, predicts all fixtures on one date, then learns that day's results. It includes cold starts. Each outcome starts with one pseudo-count. Add home-team wins and away-team losses to the home count, both teams' draws to the draw count, and home-team losses and away-team wins to the away count. Divide by the total. Two unseen teams start at equal probabilities.

The model counts previous head-to-head games once per team. It does not adjust for venue, opponent strength, injuries or recency. On the fictional history it scores 0.700045 versus 0.666667 for equal probabilities (lower is better). No real-world advantage has been demonstrated.

## License

[MIT](LICENSE). This repository covers the standalone toolkit only.
