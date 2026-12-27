"""Product-ratio functional forecast of the two sexes in each country.

Women and men in one country share a mortality level and a gap, and single-age death rates are
noisy. This method follows Hyndman, Booth and Yasmeen (2013). Each year's log death-rate schedule
is graduated with a Whittaker-Henderson smoother that penalises second differences with weight 10.
A straight Gompertz slope has second difference zero, so that weight leaves an exponential age
pattern alone. The weight was fixed before any scored origin was examined. For each country the
smoothed female and male curves are averaged (the product) and subtracted (the ratio, female minus
male). Each of those two series, after removing its mean age profile, is decomposed by a singular
value decomposition. A component is kept when its squared singular value is at least 2 percent of
the total, and at most three components are kept. Every time index is extrapolated as a random walk
with drift, the last value minus the first, divided by the number of steps. The forecast leaves
from that sex's last smoothed log curve, then adds the product's change plus half the ratio's
change, with opposite signs for women and men. Countries are not pooled with each other. A country
with only one sex is forecast from its own smoothed curves with the same component rule. Every
parameter is estimated from years up to the origin. References: Hyndman, R. J., Booth, H. and
Yasmeen, F. (2013), Coherent mortality forecasting: the product-ratio method with functional time
series models, Demography 50(1), 261-283; Whittaker, E. T. (1923), On a new method of graduation,
Proceedings of the Edinburgh Mathematical Society 41, 63-75.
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


def component_change(curves, steps):
    centre = curves.mean(axis=0)
    _, singular, vt = np.linalg.svd(curves - centre, full_matrices=False)
    power = singular ** 2
    total = power.sum()
    keep = [i for i, p in enumerate(power) if i < MAX_COMPONENTS and (total <= 0 or p / total >= MIN_SHARE)]
    if not keep:
        keep = [0]
    basis = vt[keep]
    scores = (curves - centre) @ basis.T
    drift = (scores[-1] - scores[0]) / (len(scores) - 1)
    return np.outer(steps, drift) @ basis


def forecast(history, horizon):
    by_geo = {}
    solver = None
    for (geo, sex), m in history.series.items():
        logm = log_rates(m)
        if solver is None or solver.shape[0] != logm.shape[1]:
            solver = whittaker_solver(logm.shape[1], LAM)
        by_geo.setdefault(geo, {})[sex] = smooth_curves(logm, solver)
    out = {}
    steps = np.arange(1, horizon + 1, dtype=float)
    for geo, sexes in by_geo.items():
        if "F" in sexes and "M" in sexes:
            female, male = sexes["F"], sexes["M"]
            change_product = component_change(0.5 * (female + male), steps)
            change_ratio = component_change(female - male, steps)
            out[(geo, "F")] = np.exp(female[-1] + change_product + 0.5 * change_ratio)
            out[(geo, "M")] = np.exp(male[-1] + change_product - 0.5 * change_ratio)
        else:
            for sex, curves in sexes.items():
                out[(geo, sex)] = np.exp(curves[-1] + component_change(curves, steps))
    return out
