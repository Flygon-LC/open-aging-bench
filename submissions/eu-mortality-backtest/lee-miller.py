"""Lee-Carter drift added to the last observed log death rate.

Lee-Carter writes the log death rate as an age profile plus one time index times an age pattern.
Here the age profile is the mean log rate, and the age pattern and the time index are the first
singular vectors of what remains, scaled so the age weights sum to 1. The time index is
extrapolated as a random walk with drift, the last value minus the first, divided by the number
of steps. The forecast does not leave from the fitted curve. It leaves from the last observed log
death rate and adds the age pattern times that drift, which is the jump-off used by Lee and Miller.
The fitting window is the whole history; choosing a shorter window is a separate method. Each
population is fit only on its own history. References: Lee, R. D. and Carter, L. R. (1992),
Modeling and forecasting U.S. mortality, Journal of the American Statistical Association 87(419),
659-671; Lee, R. D. and Miller, T. (2001), Evaluating the performance of the Lee-Carter method for
forecasting mortality, Demography 38(4), 537-549.
"""
import numpy as np


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def forecast(history, horizon):
    out, steps = {}, np.arange(1, horizon + 1)
    for key, m in history.series.items():
        logm = log_rates(m)
        a = logm.mean(axis=0)
        u, s, vt = np.linalg.svd(logm - a, full_matrices=False)
        b, k = vt[0], u[:, 0] * s[0]
        scale = b.sum()
        b, k = b / scale, k * scale
        drift = (k[-1] - k[0]) / (len(k) - 1)
        out[key] = np.exp(logm[-1] + np.outer(drift * steps, b))
    return out
