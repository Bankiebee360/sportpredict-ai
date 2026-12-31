# SportPredict AI 0.4.0

[2026/27 evaluation](EUROPE.md) · [Source fingerprints](europe.sha256)

Python 3.10+, standard library. Start from the repository root.

    python3 fetch_europe.py ../data --players > local.sha256
    python3 europe.py ../data --until 2026-12-31
    python3 europe.py ../data --predict E0 Arsenal Liverpool
    python3 players.py ../data > ../players.csv
    python3 -m unittest

Use --refresh on the downloader to replace 2026/27 inputs. Compare local.sha256 with europe.sha256 for exact reproducibility. Live files may be revised. Forecasts are hypothetical fixtures after the selected data cutoff. Order is home, draw, away. Use team names as recorded by Football-Data.

## Evaluation design

[Football-Data](https://www.football-data.co.uk/data.php) supplies England (E0), Spain (SP1), Germany (D1), Italy (I1) and France (F1). Each has its own model. Warm up on 2021/22. Fit on 2022/23 through 2025/26. Freeze coefficients before 2026/27. Update team state after the day's games. Only paired results with complete AvgCH, AvgCD, AvgCA prices are scored. The benchmark normalizes inverse prices. Market odds never enter model features.

- Score rates use the existing discounted goal engine. When HxG and AxG are available they enter subsequent fixtures at 60% weight. Earlier seasons use goals alone. This input shift, promotion and off-season roster changes limit comparability.
- DC uses the Dixon–Coles low-score correction on independent Poisson rates capped at five. Fit the dependence coefficient by penalized likelihood on the training scores, with a fixed grid from −0.15 to 0.03.
- The ensemble uses two ridge logistic regressions. One predicts draws using Elo and DC imbalance, combined goal rate and DC draw probability. The second estimates home advantage conditional on a decisive outcome. Multiply each conditional win probability by the remaining non-draw mass.
- Accuracy counts the highest probability, ties in home/draw/away order. Lower Brier and log loss are better. Draw Brier evaluates the binary draw event. The interval uses 10,000 paired calendar-week bootstrap samples across leagues. A positive difference favors the market. This partial season has few weeks and team dependence may persist between them. Historical replay cannot eliminate later data revisions.
- The ensemble ranked only one draw first. Its aggregate estimate of 193.69 exceeded 180 observed. This remains a limitation. The market beat the ensemble on overall probability scores in each league.

## Player analysis

[xGTables Understat archive](https://www.xgtables.io/understat-archive/) supplies 2025/26 appearances and fixtures. The script aggregates minutes, goals, assists, expected goals and expected assists by player and club. It ranks expected goal involvements per 90 minutes within each league, minimum 900 minutes per club. Includes penalties. Transfers have separate records. No current lineup or injury assumptions enter the forecasts.

|League|Highest xG + xA per 90|Club|Minutes|Rate|
|---|---|---|---:|---:|
|E0|Erling Haaland|Manchester City|2979|1.0363|
|SP1|Kylian Mbappé|Real Madrid|2623|1.1336|
|D1|Harry Kane|Bayern Munich|2385|1.3956|
|I1|Donyell Malen|Roma|1499|1.0059|
|F1|Ansu Fati|Monaco|1058|1.1221|

## Monitoring

GitHub Actions runs every Monday at 06:17 UTC and supports manual runs. The job downloads fresh league files, evaluates the season to date and saves the report and input hashes for 90 days. It has read-only repository permissions. The source range ends with 2026/27. Review the season boundary before 2027/28. Check the last covered date in each report to detect stale feeds. No external notifications or public data uploads are configured.
