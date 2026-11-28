"""Lee-Carter on the fitting window of Booth, Maindonald and Smith.

Lee-Carter fits one age pattern and one time index to the log death rates, then extrapolates the
index as a random walk with drift. Booth, Maindonald and Smith keep that model and choose how far
back the fit should start, because an early change in the pace of decline should not set the drift.
The time index used for that choice comes from the whole observed history. The last four observed
years are a check sample. Each candidate window ends just before those four years and is at least
eight years long. The window whose drift best predicts the check sample is kept, and a tie keeps
the longer window. The model is then refit from that start through the origin, so the check years
stay in the fit, and the forecast leaves from the fitted curve. The four-year check and the
eight-year minimum were fixed before any scored year was examined. Each population uses only its
own history. References: Lee, R. D. and Carter, L. R. (1992), Modeling and forecasting U.S.
mortality, Journal of the American Statistical Association 87(419), 659-671; Booth, H.,
Maindonald, J. and Smith, L. (2002), Applying Lee-Carter under conditions of variable mortality
decline, Population Studies 56(3), 325-336.
"""
import numpy as np

CHECK = 4
MIN_YEARS = 8


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def time_index(logm):
    u, s, _ = np.linalg.svd(logm - logm.mean(axis=0), full_matrices=False)
    return u[:, 0] * s[0]


def fitting_start(logm):
    n = logm.shape[0]
    if n < MIN_YEARS + CHECK:
        return 0
    k = time_index(logm)
    end = n - CHECK - 1
    best_err, best = None, 0
    for start in range(0, end - MIN_YEARS + 2):
        drift = (k[end] - k[start]) / (end - start)
        pred = k[end] + drift * np.arange(1, CHECK + 1)
        err = np.mean((pred - k[end + 1:]) ** 2)
        if best_err is None or err < best_err:
            best_err, best = err, start
    return best


def forecast(history, horizon):
    out = {}
    steps = np.arange(1, horizon + 1)
    for key, m in history.series.items():
        logm = log_rates(m)
        fitted = logm[fitting_start(logm):]
        a = fitted.mean(axis=0)
        u, s, vt = np.linalg.svd(fitted - a, full_matrices=False)
        b, k = vt[0], u[:, 0] * s[0]
        scale = b.sum()
        b, k = b / scale, k * scale
        drift = (k[-1] - k[0]) / (len(k) - 1)
        out[key] = np.exp(a + np.outer(k[-1] + drift * steps, b))
    return out
