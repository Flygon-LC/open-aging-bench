"""Coherent Lee-Carter across countries of the same sex, with a smoothed jump-off.

A Lee-Carter fit on one country copies single-age noise into the age pattern of improvement.
This method follows Li and Lee (2005): for each sex, average log death rates across the
countries in the history, take the first singular vectors of that average (after removing the
mean age profile) as the common pattern B_x and index K_t, and normalise so the ages of B_x
sum to 1. Each country's residual after removing that common surface gets its own pattern the
same way. Both indices are extrapolated as a random walk with drift, (last minus first)
divided by the number of steps. The forecast starts from a five-age moving average of the last
observed log rate (Lee and Miller 2001), not from the fitted surface, and adds the common drift
plus the country drift. Sexes are not pooled with each other. Every parameter is estimated from
years up to the origin of that call. References: Li, N. and Lee, R. (2005), Coherent mortality
forecasts for a group of populations, Demography 42(3), 575-594; Lee, R. D. and Miller, T.
(2001), Evaluating the performance of the Lee-Carter method for forecasting mortality,
Demography 38(4), 537-549.
"""
import numpy as np

SMOOTH = 5


def smooth_ages(v):
    half, out = SMOOTH // 2, np.empty(len(v))
    for j in range(len(v)):
        lo, hi = max(0, j - half), min(len(v), j + half + 1)
        out[j] = v[lo:hi].mean()
    return out


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def factor(logm):
    centre = logm.mean(axis=0)
    u, s, vt = np.linalg.svd(logm - centre, full_matrices=False)
    b, k = vt[0], u[:, 0] * s[0]
    scale = b.sum()
    if not np.isfinite(scale) or abs(scale) < 1e-8:
        return centre, np.zeros_like(centre), np.zeros(logm.shape[0])
    return centre, b / scale, k * scale


def forecast(history, horizon):
    by_sex = {}
    for (geo, sex), m in history.series.items():
        by_sex.setdefault(sex, []).append((geo, log_rates(m)))
    out, steps = {}, np.arange(1, horizon + 1)
    for sex, rows in by_sex.items():
        common = np.mean([logm for _, logm in rows], axis=0)
        a_common, b_common, k_common = factor(common)
        drift_common = (k_common[-1] - k_common[0]) / (len(k_common) - 1)
        b_smooth = smooth_ages(b_common)
        if abs(b_smooth.sum()) >= 1e-8:
            b_smooth = b_smooth * (b_common.sum() / b_smooth.sum())
        surface = a_common + np.outer(k_common, b_common)
        for geo, logm in rows:
            _, b_i, k_i = factor(logm - surface)
            drift_i = (k_i[-1] - k_i[0]) / (len(k_i) - 1)
            jump = smooth_ages(logm[-1])
            change = b_smooth * drift_common + b_i * drift_i
            out[(geo, sex)] = np.exp(jump + np.outer(steps, change))
    return out
