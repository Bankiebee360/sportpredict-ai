# Premier League forecast evaluation

The home-and-form model got 419 of 760 results right, 24 more than the original model. It ranked first on combined accuracy, Brier score and log loss. The small probability-score improvement from recent form reversed in 2024/25. Two seasons do not establish a reliable advantage.

**Draw limitation.** There were 330 home wins, 175 draws and 255 away wins. The model assigned a total of 171.26 expected draws but never chose a draw as most likely. Its draw term is always smaller than the larger win term. It missed every draw as a first choice.

## Combined

| Model | Correct | Accuracy | Brier | Log loss |
|---|---:|---:|---:|---:|
| Always home | 330/760 | 43.42% | 1.13158 | inf |
| League rates | 330/760 | 43.42% | 0.64697 | 1.06842 |
| Original | 395/760 | 51.97% | 0.60162 | 1.00870 |
| Neutral Elo | 403/760 | 53.03% | 0.57956 | 0.97442 |
| Home Elo | 412/760 | 54.21% | 0.57437 | 0.96661 |
| Home + form | 419/760 | 55.13% | 0.57396 | 0.96618 |

## 2023/24

| Model | Correct | Accuracy | Brier | Log loss |
|---|---:|---:|---:|---:|
| Always home | 175/380 | 46.05% | 1.07895 | inf |
| League rates | 175/380 | 46.05% | 0.63750 | 1.05469 |
| Original | 211/380 | 55.53% | 0.58766 | 0.99001 |
| Neutral Elo | 205/380 | 53.95% | 0.56857 | 0.96038 |
| Home Elo | 212/380 | 55.79% | 0.55815 | 0.94562 |
| Home + form | 217/380 | 57.11% | 0.55603 | 0.94267 |

## 2024/25

| Model | Correct | Accuracy | Brier | Log loss |
|---|---:|---:|---:|---:|
| Always home | 155/380 | 40.79% | 1.18421 | inf |
| League rates | 155/380 | 40.79% | 0.65643 | 1.08215 |
| Original | 184/380 | 48.42% | 0.61558 | 1.02739 |
| Neutral Elo | 198/380 | 52.11% | 0.59055 | 0.98846 |
| Home Elo | 200/380 | 52.63% | 0.59059 | 0.98760 |
| Home + form | 202/380 | 53.16% | 0.59190 | 0.98968 |

## How to reproduce

Run `python3 benchmark.py` from the repository root to regenerate the three tables and `python3 -m unittest` to verify the snapshot and check the combined score with the original CSV evaluator.

- Warm-up uses all 760 games in 2021/22 and 2022/23. Evaluate 2023/24 and 2024/25 in date order. Each day's predictions precede any updates from that date. Ratings carry across seasons, including returning teams. New teams start at 1500.
- The original model pools all previous results. League rates use all prior league results plus one pseudo-count per outcome. Always home assigns zero probability to every draw and away win, producing infinite log loss.
- Elo uses K = 24. With home minus away rating difference plus bonuses D, normalize the three weights r, (2/3)√r, 1 where r = 10^(D/400). Update using actual points (1, 0.5, 0) minus expected points. Home Elo adds 60 rating points. Home + form also adds 100 times the difference in mean points from each side's last five games, using available games or 0.5 for new teams. These are fixed assumptions.
- Accuracy uses the highest probability with ties resolved in home, draw, away order. Lower is better for multiclass Brier (sum of squared errors per match) and natural-log loss. This historical comparison has no independent season left for validating model selection.

## Data

[epl.csv](epl.csv) contains derived results from the public-domain [OpenFootball JSON collection](https://github.com/openfootball/football.json). For each folder 2021-22 through 2024-25, save en.1.json as YYYY-YY.json and run `python3 import_epl.py FOLDER > rebuilt.csv`. The bundled snapshot is authoritative for these tables. Upstream files can change.

Checked all 1,520 home/away pairings, dates and full-time scores against [Football-Data England](https://www.football-data.co.uk/englandm.php) E0.csv files for 2122, 2223, 2324 and 2425 after normalizing team names. Zero differences. Only OpenFootball-derived data is distributed.
