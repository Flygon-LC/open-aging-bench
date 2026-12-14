"""Coherent functional forecast: countries of the same sex share one age pattern of change.

Single-age death rates are noisy, and a fit on one country copies that noise into the forecast.
This method combines two published ideas. Each year's log death-rate schedule is graduated with a
Whittaker-Henderson smoother that penalises second differences with weight 10. A straight Gompertz
slope has second difference zero, so that weight leaves an exponential age pattern alone. The weight
was fixed before any scored origin was examined. For each sex, the smoothed curves are averaged
across countries. After removing the mean age profile, a singular value decomposition keeps a
component when its squared singular value is at least 2 percent of the total, and at most three
components. Each country then keeps the residual against that common surface and takes the first
singular vector of the residual. Every time index is extrapolated as a random walk with drift, the
last value minus the first, divided by the number of steps. The forecast leaves from that country's
last smoothed log curve and adds the common change plus the residual change. Sexes are not pooled.
Every parameter is estimated from years up to the origin. References: Hyndman, R. J. and Ullah, M. S.
(2007), Robust forecasting of mortality and fertility rates: a functional data approach, Computational
Statistics and Data Analysis 51(10), 4942-4956; Li, N. and Lee, R. (2005), Coherent mortality forecasts
for a group of populations, Demography 42(3), 575-594; Whittaker, E. T. (1923), On a new method of
graduation, Proceedings of the Edinburgh Mathematical Society 41, 63-75.
"""
import numpy as np

LAM = 10
MAX_COMPONENTS = 3
MIN_SHARE = 0.02


def log_rates(m):
    filled = np.where(np.isfinite(m) & (m > 0), m, np.nan)
    col = np.nanmean(filled, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(filled))
    return np.log(np.where(np.isfinite(filled), filled, col))


def whittaker_solver(n_ages, lam):
    second = np.diff(np.eye(n_ages), n=2, axis=0)
    return np.linalg.inv(np.eye(n_ages) + lam * (second.T @ second))


def smooth_curves(logm, solver):
    return np.vstack([solver @ row for row in logm])


def components(curves):
    centre = curves.mean(axis=0)
    _, singular, vt = np.linalg.svd(curves - centre, full_matrices=False)
    power = singular ** 2
    total = power.sum()
    keep = [i for i, p in enumerate(power) if i < MAX_COMPONENTS and (total <= 0 or p / total >= MIN_SHARE)]
    if not keep:
        keep = [0]
    basis = vt[keep]
    scores = (curves - centre) @ basis.T
    return centre, basis, scores


def first_change(curves, steps):
    centre = curves.mean(axis=0)
    _, singular, vt = np.linalg.svd(curves - centre, full_matrices=False)
    if singular.size == 0 or not np.isfinite(singular[0]) or singular[0] <= 0:
        return np.zeros((len(steps), curves.shape[1]))
    scores = (curves - centre) @ vt[0]
    drift = (scores[-1] - scores[0]) / (len(scores) - 1)
    return np.outer(steps, np.array([drift])) * vt[0]


def forecast(history, horizon):
    by_sex = {}
    solver = None
    for (geo, sex), m in history.series.items():
        logm = log_rates(m)
        if solver is None or solver.shape[0] != logm.shape[1]:
            solver = whittaker_solver(logm.shape[1], LAM)
        by_sex.setdefault(sex, []).append((geo, smooth_curves(logm, solver)))
    out = {}
    steps = np.arange(1, horizon + 1, dtype=float)
    for sex, rows in by_sex.items():
        common = np.mean([curves for _, curves in rows], axis=0)
        centre, basis, scores = components(common)
        fitted = centre + scores @ basis
        drift = (scores[-1] - scores[0]) / (len(scores) - 1)
        common_change = np.outer(steps, drift) @ basis
        for geo, curves in rows:
            extra = first_change(curves - fitted, steps)
            out[(geo, sex)] = np.exp(curves[-1] + common_change + extra)
    return out
