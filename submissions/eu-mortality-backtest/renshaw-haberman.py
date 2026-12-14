"""Lee-Carter with a cohort residual, held fixed in the forecast.

The log death rate gets an age profile, a time index, and a year-of-birth effect, following
Renshaw and Haberman. The age profile is the mean log rate. What remains is decomposed by its
first singular vectors, and the age weights are scaled to sum to 1. The time index is extrapolated
as a random walk with drift, the last value minus the first, divided by the number of steps. The
residual after that fit is averaged along each cohort, the cells of constant year of birth. In a
later year those averages are added back for every cohort that appeared in the history. A cohort
born after the origin has no average, so it adds nothing. The forecast leaves from this fitted
surface. Populations are not pooled, and the cohort averages are not smoothed or searched.
References: Lee, R. D. and Carter, L. R. (1992), Modeling and forecasting U.S. mortality, Journal
of the American Statistical Association 87(419), 659-671; Renshaw, A. E. and Haberman, S. (2006),
A cohort-based extension to the Lee-Carter model for mortality reduction factors, Insurance:
Mathematics and Economics 38(3), 556-570.
"""
import numpy as np


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def cohort_means(resid, ages):
    cohort = np.arange(resid.shape[0])[:, None] - ages[None, :]
    flat_c = cohort.ravel()
    uniq, inverse = np.unique(flat_c, return_inverse=True)
    sums = np.bincount(inverse, weights=resid.ravel())
    counts = np.bincount(inverse)
    means = np.zeros(int(flat_c.max() - flat_c.min()) + 1)
    means[uniq - flat_c.min()] = sums / counts
    return means, int(flat_c.min())


def forecast(history, horizon):
    ages = np.asarray(history.ages, dtype=int)
    out, steps = {}, np.arange(1, horizon + 1)
    for key, m in history.series.items():
        logm = log_rates(m)
        a = logm.mean(axis=0)
        u, s, vt = np.linalg.svd(logm - a, full_matrices=False)
        b, k = vt[0], u[:, 0] * s[0]
        scale = b.sum()
        b, k = b / scale, k * scale
        means, origin = cohort_means(logm - (a + np.outer(k, b)), ages)
        drift = (k[-1] - k[0]) / (len(k) - 1)
        future_k = k[-1] + drift * steps
        cohort = (len(k) - 1 + steps[:, None]) - ages[None, :]
        index = cohort - origin
        effect = np.zeros(index.shape)
        valid = (index >= 0) & (index < len(means))
        effect[valid] = means[index[valid]]
        out[key] = np.exp(a + np.outer(future_k, b) + effect)
    return out
