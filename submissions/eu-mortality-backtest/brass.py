"""Brass relational model on the log death rate, added to the last observed curve.

Brass relates a life table to a standard schedule by a level and a slope. The usual
standard is the logit of survivorship. This series is a death rate at every age, including
the last age, where survivorship has no next age to turn back into a rate. The same two
parameters are therefore fit to the log death rate. For each population the standard shape
is the mean log death rate by age, centered so the slope multiplies departures from the
average age. Each year, ordinary least squares gives a level and a slope against that
shape. Both series use the whole history. Each is extrapolated as a random walk with
drift, the last value minus the first, divided by the number of steps. The forecast does
not leave from the fitted curve. It starts from the last observed log death rate and adds
the level drift plus the slope drift times the centered shape. A zero or a gap is filled
with that age's mean positive rate before the fit. Each population is fit only on its own
history. The standard, the centering, and the drift were fixed before looking at any
scored year. Reference: Brass, W. (1971), On the scale of mortality, in Biological Aspects
of Demography, Taylor and Francis, London, 69-110.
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
        shape = logm.mean(axis=0)
        shape = shape - shape.mean()
        denom = np.dot(shape, shape)
        level = logm.mean(axis=1)
        if denom > 0:
            beta = ((logm - level[:, None]) @ shape) / denom
        else:
            beta = np.zeros(len(level))
        d_level = (level[-1] - level[0]) / (len(level) - 1)
        d_beta = (beta[-1] - beta[0]) / (len(beta) - 1)
        change = d_level + d_beta * shape
        out[key] = np.exp(logm[-1] + np.outer(steps, change))
    return out
