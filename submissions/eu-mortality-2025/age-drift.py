"""Per-age log-linear drift baseline: each age's log death rate follows its own straight-line trend.

For each population and single age, fit ln m(x, t) = a_x + b_x t by least squares over the last 15
observed years (zeros and gaps skipped), then extend the line. This is the classic "rates fall at a
constant percentage per year" assumption, fitted age by age with no smoothing across ages and no
pooling across countries, so it overreacts to noise at ages with few deaths.
"""
import numpy as np

WINDOW = 15


def forecast(history, horizon):
    years = history.years[-WINDOW:].astype(float)
    future = history.origin + 1 + np.arange(horizon, dtype=float)
    out = {}
    for key, m in history.series.items():
        recent = m[-WINDOW:]
        fc = np.empty((horizon, recent.shape[1]))
        for j in range(recent.shape[1]):
            y = recent[:, j]
            ok = np.isfinite(y) & (y > 0)
            if ok.sum() >= 3:
                b, a = np.polyfit(years[ok], np.log(y[ok]), 1)
                fc[:, j] = np.exp(a + b * future)
            else:
                fc[:, j] = np.nanmean(np.where(y > 0, y, np.nan)) if ok.any() else 1e-5
        out[key] = fc
    return out
