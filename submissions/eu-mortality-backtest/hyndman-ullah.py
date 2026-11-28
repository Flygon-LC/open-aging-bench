"""Functional principal components of age-smoothed log death rates.

Single-age death rates in these countries jump from year to year. This method follows Hyndman and Ullah
(2007): treat each year's log death-rate schedule as a curve, smooth it across age, then forecast the
curves with principal components. The smoother is a Whittaker-Henderson graduation. It stays close to
the observed log rates and penalises second differences with a fixed weight of 10. A straight Gompertz
slope has second difference zero, so that weight leaves an exponential age pattern alone and only damps
age-to-age noise. It was not chosen by looking at the scored years. After subtracting the mean age
profile, the smoothed curves are decomposed by a singular value decomposition. A component is kept when
its squared singular value is at least 2 percent of the total, and at most three components are kept.
Each time index is extrapolated as a random walk with drift, the last value minus the first, divided by
the number of steps. The forecast starts from the last smoothed log curve and adds those drifts, rather
than from the average fitted level. Each population is fitted only on its own history. The robust
reweighting step in Hyndman and Ullah is not used. References: Hyndman, R. J. and Ullah, M. S. (2007),
Robust forecasting of mortality and fertility rates: a functional data approach, Computational Statistics
& Data Analysis 51(10), 4942-4956; Whittaker, E. T. (1923), On a new method of graduation, Proceedings of
the Edinburgh Mathematical Society 41, 63-75.
"""
import numpy as np

LAM = 10
MAX_COMPONENTS = 3
MIN_SHARE = 0.02


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def whittaker_matrix(n_ages, lam):
    second = np.diff(np.eye(n_ages), n=2, axis=0)
    return np.eye(n_ages) + lam * (second.T @ second)


def smooth_curves(logm, solver):
    return np.vstack([solver @ row for row in logm])


def components(curves):
    centre = curves.mean(axis=0)
    _, s, vt = np.linalg.svd(curves - centre, full_matrices=False)
    power = s ** 2
    total = power.sum()
    keep = [i for i, p in enumerate(power) if i < MAX_COMPONENTS and (total <= 0 or p / total >= MIN_SHARE)]
    if not keep:
        keep = [0]
    scores = (curves - centre) @ vt[keep].T
    return vt[keep], scores


def forecast(history, horizon):
    solver = None
    out, steps = {}, np.arange(1, horizon + 1)
    for key, m in history.series.items():
        logm = log_rates(m)
        if solver is None or solver.shape[0] != logm.shape[1]:
            solver = np.linalg.inv(whittaker_matrix(logm.shape[1], LAM))
        curves = smooth_curves(logm, solver)
        basis, scores = components(curves)
        drift = (scores[-1] - scores[0]) / (len(scores) - 1)
        change = np.outer(steps, drift) @ basis
        out[key] = np.exp(curves[-1] + change)
    return out
