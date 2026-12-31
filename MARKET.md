# SportPredict AI v0.3.0 · Premier League market comparison

**Insufficient evidence of an advantage.** On the 380 fixtures ending 24 May 2026, the calibrated blend picked two more results correctly than the closing market. The market had better probability scores. The model's Brier skill relative to closing was −1.18%.

| Forecast | Correct | Accuracy | Brier ↓ | Log loss ↓ |
|---|---:|---:|---:|---:|
| Elo with home advantage and form |185|48.68%|0.61882|1.02728|
| Poisson with goals and xG |191|50.26%|0.61522|1.02684|
| Equal blend |190|50.00%|0.61420|1.02310|
| Calibrated blend (primary) |190|50.00%|0.61491|1.02139|
| Earlier market |188|49.47%|0.61002|1.01525|
| Closing market |188|49.47%|0.60774|1.01177|

## Reproduce with Python 3.10+

Run from this repository. The first command fetches ten CSVs or checks existing copies against sources.sha256. A changed upstream file fails verification. Keep matching local copies to reproduce the exact run. Raw third-party data stays outside the repository.

    python3 snapshots.py ../sport-data
    python3 validate.py ../sport-data --log ../predictions.csv > ../metrics.json
    python3 validate.py ../sport-data --predict Arsenal Liverpool
    python3 -m unittest

The last forecast uses the end-of-season snapshot. Probability arrays are home, draw, away. The predictions CSV is a historical reconstruction, not a record of live publication. [Full aggregate output](metrics.json) includes all 16 calibration trials, observed frequencies and warnings.

## Protocol

- Match [Football-Data](https://www.football-data.co.uk/englandm.php) E0.csv and [xGTables Understat archive](https://www.xgtables.io/understat-archive/premier-league/2025-26/) fixtures by season and ordered teams. Check dates, full-time scores and reliability flags. All 1,900 matched. Use AvgH/D/A and AvgCH/CD/CA separately. Normalize reciprocal decimal odds to sum to one. Odds are benchmarks only.
- Warm up in 2021/22 and 2022/23. Fit calibration on 760 walk-forward predictions in 2023/24 and 2024/25. Score only 2025/26. Update team states after every completed day, never using today's xG or scores for today's predictions. Archived data may contain later revisions. The earlier Elo study had inspected partial 2025/26 data for completeness. This is a retrospective test.
- Retain the [previous Elo model](REPORT.md). For attack and goals conceded, use a Gamma prior (shape 8.4, rate 6) with discounted Poisson updates. Each game adds 40% goals and 60% historical match xG as fractional counts. Past counts and exposure decay by 0.94 per appearance. This is approximate Bayesian shrinkage. Scale attack and opposing defensive rates relative to 1.4, multiplying by 1.55 home and 1.25 away. Independent Poisson scorelines give outcome and goals probabilities.
- Average Elo and Poisson probabilities equally. Raise to a power, multiply the draw weight separately and renormalize. Both parameters use the grid 0.85, 1, 1.15, 1.3. Minimum development Brier selected 1.3 for both, at the grid boundary. Calibration improved development Brier by 0.00195 but worsened test Brier by 0.00071. Flag possible overfitting. Preserve this result and reserve new data for future changes.
- The primary comparison uses the paired difference in three-way Brier score (model minus closing) of +0.00717. A seeded Monte Carlo bootstrap resampled calendar weeks 10,000 times. The approximate 95% interval was −0.00532 to +0.02055. Dependence across weeks can remain. Other comparisons are exploratory. Do not select a winner on these data and claim independent confirmation.
- For each top pick the mean change from earlier to closing normalized probability was −0.42 percentage points. This closing-line proxy uses average prices without exact execution timestamps. It measures movement only. No returns were tested.
- Reliability rows in metrics.json give lower bin edge in percent, sample count, mean probability, observed rate, approximate Wilson lower and upper bounds, and a warning below 30 observations. Bounds assume independent matches. The calibrated model expected 92.24 draws versus 104 observed. Neither it nor the closing market ranked any draw first. Among 333 fixtures with draw probability in [20%,30%), the model averaged 25.29% versus 28.23% observed.
- Secondary Poisson forecasts at a 50% threshold got 217/380 over-2.5 outcomes and 215/380 both-teams-scoring outcomes right. Binary Brier scores were 0.25159 and 0.24648 respectively. These use a different scale from the main table and have no market comparison here.
