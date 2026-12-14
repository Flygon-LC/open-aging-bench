"""Age-period-cohort model on the log death rate, added to the last observed curve.

Each population is written as a sum of an age schedule, a period index, and a cohort index.
The age schedule is the mean log death rate at that age. The period index is the mean residual
across ages in that year. The cohort index is the mean of what remains along each birth year,
calendar year minus age. Age, period and cohort are linearly dependent, so the straight line in
the cohort index is removed and left in the period; that line is the only identification
constraint, and it is not chosen by looking at the scored years. The period index is extrapolated
as a random walk with drift, the last value minus the first, divided by the number of steps. A
future cohort that was never observed contributes zero. The forecast leaves from the last observed
log death rate and adds the period drift plus the change in cohort effect. Populations are not
pooled. References: Holford, T. R. (1983), The estimation of age, period and cohort effects for
vital rates, Biometrics 39(2), 311-324; Clayton, D. and Schifflers, E. (1987), Models for temporal
variation in cancer rates, II, Statistics in Medicine 6(4), 469-481.
"""
import numpy as np


def log_rates(m):
    filled = np.where(np.isfinite(m) & (m > 0), m, np.nan)
    col = np.nanmean(filled, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(filled))
    return np.log(np.where(np.isfinite(filled), filled, col))


def cohort_index(residual):
    n_years, n_ages = residual.shape
    cohort = np.arange(n_years)[:, None] - np.arange(n_ages)[None, :]
    shift = int(cohort.min())
    flat = (cohort - shift).ravel()
    totals = np.bincount(flat, weights=residual.ravel())
    counts = np.bincount(flat)
    gamma = totals / np.maximum(counts, 1)
    positions = np.arange(gamma.size) + shift
    center = positions - positions.mean()
    slope = np.dot(center, gamma - gamma.mean()) / np.dot(center, center)
    line = gamma.mean() + slope * center
    return gamma - line, shift


def cohort_at(gamma, shift, cohort):
    idx = cohort - shift
    out = np.zeros(cohort.shape, dtype=float)
    ok = (idx >= 0) & (idx < gamma.size)
    out[ok] = gamma[idx[ok]]
    return out


def forecast(history, horizon):
    ages = np.arange(np.asarray(history.ages).size)
    steps = np.arange(1, horizon + 1)
    out = {}
    for key, m in history.series.items():
        logm = log_rates(m)
        n_years = logm.shape[0]
        age = logm.mean(axis=0)
        period = (logm - age).mean(axis=1)
        gamma, shift = cohort_index(logm - age - period[:, None])
        drift = (period[-1] - period[0]) / (n_years - 1)
        origin = (n_years - 1) - ages
        rows = []
        for step in steps:
            future = (n_years - 1 + int(step)) - ages
            rows.append(drift * float(step) + cohort_at(gamma, shift, future) - cohort_at(gamma, shift, origin))
        out[key] = np.exp(logm[-1] + np.vstack(rows))
    return out
