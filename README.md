# SportPredict AI

How well did your match probabilities hold up after the final whistle? This Python toolkit evaluates forecasts for sports with three possible results. It runs offline with no dependencies beyond Python 3.10 or newer. It does not generate predictions or require the hosted app.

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
