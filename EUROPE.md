# Five-league replay through 2026-12-31

|League|Model|Correct|Accuracy|Brier|Log loss|Draw Brier|
|---|---|---:|---:|---:|---:|---:|
|E0|Elo|87/180|48.33%|0.62421|1.03496|0.21124|
|E0|DC|87/180|48.33%|0.61581|1.02651|0.20816|
|E0|Ensemble|87/180|48.33%|0.61536|1.02149|0.20790|
|E0|Market|89/180|49.44%|0.61340|1.02208|0.20840|
|SP1|Elo|94/172|54.65%|0.56134|0.95476|0.18118|
|SP1|DC|91/172|52.91%|0.57714|0.97542|0.18113|
|SP1|Ensemble|94/172|54.65%|0.55715|0.94720|0.17510|
|SP1|Market|97/172|56.40%|0.53479|0.91015|0.17404|
|D1|Elo|70/126|55.56%|0.58333|0.97931|0.16990|
|D1|DC|66/126|52.38%|0.58265|0.97833|0.17016|
|D1|Ensemble|70/126|55.56%|0.58165|0.97439|0.17018|
|D1|Market|69/126|54.76%|0.57512|0.96673|0.17047|
|I1|Elo|94/160|58.75%|0.53691|0.91885|0.15344|
|I1|DC|91/160|56.88%|0.56453|0.95791|0.15862|
|I1|Ensemble|92/160|57.50%|0.54683|0.93606|0.15754|
|I1|Market|95/160|59.38%|0.54653|0.93458|0.15457|
|F1|Elo|64/126|50.79%|0.59724|1.00171|0.16305|
|F1|DC|65/126|51.59%|0.59754|1.00158|0.16355|
|F1|Ensemble|68/126|53.97%|0.59416|0.99710|0.16300|
|F1|Market|66/126|52.38%|0.57951|0.97325|0.16505|
|All|Elo|409/764|53.53%|0.58059|0.97793|0.17760|
|All|DC|400/764|52.36%|0.58788|0.98858|0.17807|
|All|Ensemble|411/764|53.80%|0.57885|0.97508|0.17634|
|All|Market|416/764|54.45%|0.56980|0.96138|0.17599|

Coverage by competition

- E0 through 2026-12-30, 0 omitted for missing closing prices
- SP1 through 2026-12-21, 0 omitted for missing closing prices
- D1 through 2026-12-20, 0 omitted for missing closing prices
- I1 through 2026-12-20, 0 omitted for missing closing prices
- F1 through 2026-12-13, 0 omitted for missing closing prices

Paired weekly bootstrap 95% interval for ensemble minus market Brier [0.00311, 0.01558].
Draws observed, expected and ranked first 180 193.69 1
