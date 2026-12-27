"""Age-period model: one common drift added to the last observed log death rate.

The age-period model writes the log death rate as an age profile plus one time index, with
no age-specific slope. It is the Lee-Carter model with that slope fixed at one, so every
age moves by the same amount on the log scale. For each population the time index is the
mean log death rate across ages. It uses the whole history and is extrapolated as a random
walk with drift, the last value minus the first, divided by the number of steps. The
forecast does not leave from the fitted age profile. It starts from the last observed log
death rate and adds that one drift at every age. A zero or a gap is filled with that age's
mean positive rate before the mean is taken. Each population is fit only on its own
history. The common slope and the drift were fixed before looking at any scored year.
Reference: Lee, R. D. and Carter, L. R. (1992), Modeling and forecasting U.S. mortality,
Journal of the American Statistical Association 87(419), 659-671.
"""
import numpy as np


def positive_rates(m):
    filled = np.where(np.isfinite(m) & (m > 0), m, np.nan)
    col = np.nanmean(filled, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(filled))
    return np.where(np.isfinite(filled), filled, col)


def forecast(history, horizon):
    steps = np.arange(1, horizon + 1, dtype=float)
    out = {}
    for key, m in history.series.items():
        logm = np.log(positive_rates(m))
        level = logm.mean(axis=1)
        drift = (level[-1] - level[0]) / (len(level) - 1)
        out[key] = np.exp(logm[-1] + drift * steps[:, None])
    return out
