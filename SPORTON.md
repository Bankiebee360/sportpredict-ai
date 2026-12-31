# Sporton AI · 0.5.0

## Match centre

    python3 fetch_europe.py ../data --refresh
    python3 dashboard.py ../data --output ../Sporton_AI.html
    python3 -m unittest

Open the generated HTML in a browser. The optional --days flag accepts 1–14 UTC calendar dates including today. Display times use Lagos time. The dashboard workflow is scheduled for 05:37 and 17:37 UTC and supports manual dispatch. Each run creates a new downloadable snapshot. Existing copies remain fixed.

ESPN public scoreboards supply scheduled fixtures. Team names require an explicit match or alias. The builder requests ESPN summaries within three hours of kickoff and displays an XI only when it finds eleven starters. Feed coverage varies. A missing report does not establish availability. Rebuild near kickoff for newer lineups.

For verified additions, use --availability PATH with a UTF-8 CSV headed event_id,player,status,source. Match ESPN event IDs to the fixture links. Supported statuses are injured, suspended, doubtful and available. Review entries before distributing snapshots. The scheduled task uses public feeds only. Reports are displayed as context and never change model probabilities.

## Calibration check

The engine fits the v0.4 model through 2024/25 separately for each league. It uses 2025/26 for draw calibration in ten-point bands and conditional home-win calibration in twenty-point bands. Each adjustment uses the mean outcome residual shrunk towards zero by 100 prior observations. A team can update its ratings only after the match day. The older model trained through 2025/26, so differences reflect both the new calibration and the shorter fit period.

Using the same 764 matches as [the earlier evaluation](EUROPE.md), through 31 December 2026, yielded these retrospective results.

| Model | Correct | Brier ↓ | Draw Brier ↓ |
|---|---:|---:|---:|
| Sporton 0.5 |409|0.57787|0.17617|
| Version 0.4 |411|0.57885|0.17634|
| Closing market |416|0.56980|0.17599|

The new model expected 193.4 draws, observed 180 and ranked a draw first once. Only small changes in probability quality are visible. The outcomes were already known during development. A later independent test is needed.
