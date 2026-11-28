"""Lee-Carter (1992) baseline, fitted separately to each population.

ln m(x, t) = a_x + b_x k_t + e. a_x is the mean log rate by age over the fitting years (from 1995), b_x
and k_t the first singular vectors of the centred matrix (normalised so sum b_x = 1), and k_t is
forecast as a random walk with drift (drift = (k_T - k_1) / (T - 1)). No re-estimation of k_t to match
observed deaths, and forecasts jump off from the fitted a_x + b_x k_T rather than the last observed
rates. Reference: Lee, R. D. and Carter, L. R. (1992), Modeling and forecasting U.S. mortality,
Journal of the American Statistical Association 87(419), 659-671.
"""
import numpy as np


def forecast(history, horizon):
    out = {}
    for key, m in history.series.items():
        logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
        col_mean = np.nanmean(logm, axis=0)
        logm = np.where(np.isfinite(logm), logm, col_mean)  # fill gaps with the age's mean
        a = logm.mean(axis=0)
        u, s, vt = np.linalg.svd(logm - a, full_matrices=False)
        b, k = vt[0], u[:, 0] * s[0]
        scale = b.sum()
        b, k = b / scale, k * scale
        drift = (k[-1] - k[0]) / (len(k) - 1)
        kf = k[-1] + drift * np.arange(1, horizon + 1)
        out[key] = np.exp(a + np.outer(kf, b))
    return out
