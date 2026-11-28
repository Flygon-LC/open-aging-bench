"""Lee-Carter with a smoothed jump-off and age-smoothed improvement rates.

Single-age death rates in mid-sized countries are noisy, and both the naive forecast and plain Lee-Carter
carry that noise forward. This method separates level from trend and smooths each across neighbouring ages:
1. Jump-off level: for each age, a straight line in log m_x fitted to the last 5 observed years and read at
   the origin year, then a centred 5-age moving average of those values (shorter windows at the edges).
2. Improvement rate: Lee-Carter (1992) fitted on all years from 1995 (a_x, then b_x and k_t from the first
   singular vectors of the centred log rates, sum b_x = 1). b_x is smoothed with the same 5-age moving
   average and k_t is extrapolated as a random walk with drift.
Forecast: ln m(x, origin + h) = jump_x + b_x * drift * h. Each population is fitted on its own; no parameter
comes from outside its history. Starting from smoothed recent rates rather than fitted ones follows the
jump-off choice discussed in the Lee-Carter literature (e.g. Lee and Miller 2001, Demography 38(4)).
"""
import numpy as np

LEVEL_YEARS, SMOOTH = 5, 5


def smooth_ages(v, width=SMOOTH):
    half, out = width // 2, np.empty_like(v)
    for j in range(len(v)):
        lo, hi = max(0, j - half), min(len(v), j + half + 1)
        out[j] = v[lo:hi].mean()
    return out


def forecast(history, horizon):
    out = {}
    years = history.years.astype(float)
    for key, m in history.series.items():
        logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
        logm = np.where(np.isfinite(logm), logm, np.nanmean(logm, axis=0))
        # 1. jump-off level
        t, recent = years[-LEVEL_YEARS:], logm[-LEVEL_YEARS:]
        slope, icept = np.polyfit(t, recent, 1)
        jump = smooth_ages(icept + slope * years[-1])
        # 2. improvement rate from Lee-Carter
        a = logm.mean(axis=0)
        u, s, vt = np.linalg.svd(logm - a, full_matrices=False)
        b, k = vt[0], u[:, 0] * s[0]
        scale = b.sum()
        b, k = smooth_ages(b / scale), k * scale
        drift = (k[-1] - k[0]) / (len(k) - 1)
        steps = np.arange(1, horizon + 1)[:, None]
        out[key] = np.exp(jump[None, :] + b[None, :] * drift * steps)
    return out
