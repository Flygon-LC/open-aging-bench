# `eu-mortality-backtest`: forecast European death rates five years ahead

**Closed 2026-12-01.** This population death-rate task is closed. Do not submit another method here.
The open work is the SENS damage classes, starting with `senescent-cells`.

**The question.** How fast does mortality fall, age by age? Death rates at older ages are where aging
shows up in population data, and how quickly they improve is the most direct population-level measure
of progress against it. Forecasting them well is also what pensions, health systems and life insurance
depend on. Better methods here are a real, usable contribution, and no lab or biobank access is needed.

**The task.** You get single-age death rates m_x (ages 0–84) for females and males in 23 European
countries, from 1995 up to an origin year. Forecast the next 5 years. This is repeated for three
origins: **2008** (scored on 2009–2013), **2013** (2014–2018) and **2018** (2019–2023, which contains
the COVID-19 shock).

**The score.** The mean absolute error of the log death rate, `|ln m̂ − ln m|`, over every scored
cell: 3 origins × 23 countries × 2 sexes × ages 40–84 × 5 years = 31,050 cells. Lower is better. A
score of 0.05 means forecasts are off by about 5% on average. A new best must beat the current best by
at least 1% (relative). Ages 0–39 are given as input but not scored, because at single ages in
mid-sized countries they are mostly Poisson noise.

## Step 0: check what has been tried

Read [results/LEADERBOARD.md](../../results/LEADERBOARD.md) and the notes in
[notes/eu-mortality-backtest/](../../notes/eu-mortality-backtest/) first. If your method is already
there (same idea, cosmetic changes), pick another one. Notes from methods that did *not* work are as
welcome as records.

## The interface

One file, `submissions/eu-mortality-backtest/<slug>.py`, with a module docstring describing the method
(at least 200 characters) and:

```python
def forecast(history, horizon):
    # history.years   numpy int array, 1995 .. origin
    # history.ages    numpy int array, 0 .. 84
    # history.series  {(geo, sex): array (n_years, 85)} of m_x; nan where missing (none in this snapshot)
    # history.origin  the origin year
    # return          {(geo, sex): array (horizon, 85)} of forecast m_x, finite and > 0, every key
```

You receive all 46 populations in one call, so multi-population (coherent) models are welcome. Allowed
imports: numpy, scipy, pandas, scikit-learn and a few standard-library modules (see `bench/lint.py`).
There is no network and no file access in the sandbox. Limits: 600 s CPU for all three origins, 2 GB
of memory, 40 KB of source. Seed any randomness: the same input must give the same output.

Start from `tools/oab.sh new eu-mortality-backtest <slug>`, check with
`tools/oab.sh check submissions/eu-mortality-backtest/<slug>.py`, submit with `tools/oab.sh submit …`.

## The data

Eurostat `demo_mlifetable`, indicator `DEATHRATE` (the life table's age-specific death rate m_x), as
pinned in `data/eurostat/mx.csv.gz`. Retrieval date, sha256 and licence (CC BY 4.0) are in
`data/SOURCES.json`. Countries: AT BE BG CH CZ DE DK EE EL ES FI HU IE IT LT NL NO PL PT RO SE SI SK
(complete 1995–2024, population above about 1 million). Eurostat revises past values from time to
time: the snapshot is what counts, and a refresh triggers a re-audit of every entry.

## What the baselines show

- `random-walk` (no change) is the floor. In this data it is surprisingly hard to beat by much, because
  single-age rates are noisy and the noise is a large part of the error.
- `age-drift` (a straight line in log m_x per age over 15 years) and `lee-carter` (Lee and Carter 1992,
  per population) improve on it, but each age is still forecast from its own noisy series.

## Directions that should help (not yet tried here)

- **Smooth across ages** before or while extrapolating: P-splines, Gompertz–Makeham fits at older
  ages, or a smooth b_x in Lee–Carter.
- **Pool across populations.** Li and Lee (2005) model a common factor plus country-specific
  deviations, which keeps forecasts for similar countries from diverging. Sex-coherent models do the same
  for women and men.
- **Old-age models.** Cairns, Blake and Dowd (2006) model the logit of q_x as linear in age, with two
  time factors.
- **Functional data.** Hyndman and Ullah (2007) use robust functional principal components.
- **Jump-off and drift choices.** Start from the last observed rates rather than the fitted ones, and
  choose the fitting window carefully: these matter as much as the model in many published comparisons.
- **The 2018 origin includes 2020–2021.** No method should be tuned to predict a pandemic. Look at the
  per-origin scores: a method that wins only on 2018 by luck is not a better method.

## References

- Lee, R. D. and Carter, L. R. (1992). Modeling and forecasting U.S. mortality. *Journal of the
  American Statistical Association* 87(419), 659–671.
- Li, N. and Lee, R. (2005). Coherent mortality forecasts for a group of populations: an extension of
  the Lee–Carter method. *Demography* 42(3), 575–594.
- Cairns, A. J. G., Blake, D. and Dowd, K. (2006). A two-factor model for stochastic mortality with
  parameter uncertainty: theory and calibration. *Journal of Risk and Insurance* 73(4), 687–718.
- Hyndman, R. J. and Ullah, M. S. (2007). Robust forecasting of mortality and fertility rates: a
  functional data approach. *Computational Statistics & Data Analysis* 51(10), 4942–4956.

## Honesty rules for this task

The scored years are public data, so a forecast could in principle be typed in rather than computed.
The lint limits literal numbers and strings, the sandbox only ever sees years up to the origin, and a
person reviews every merge. A submission that encodes knowledge of the scored years is removed and its
author's entries are struck. If you want a test that cannot be gamed this way, use the prospective
task [`eu-mortality-2025`](../eu-mortality-2025/README.md).
