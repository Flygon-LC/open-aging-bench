"""Coherent age P-spline: countries of the same sex share one smooth improvement.

A separate P-spline on one country copies single-age noise into that country's rate of change.
This method keeps the cubic age smoother of Eilers and Marx and the common-factor idea of Li and
Lee. The basis has a knot every five years, and a second-difference penalty pulls the coefficients
toward a straight line in age. The penalty weight is chosen once per sex by generalised
cross-validation on the average log schedule, from nine powers of ten between one hundredth and
one million. That grid was fixed before any scored origin was examined. Every country of that sex
is then smoothed with the same weight. The coefficient path of the average is extrapolated as a
random walk with drift, the last vector minus the first, divided by the number of steps. That one
drift is added to each country's last coefficient vector. A country's own coefficient path does not
keep a separate drift, so the sex group shares a single age pattern of improvement while each
forecast leaves from that country's last smoothed curve. Sexes are not pooled. References: Eilers,
P. H. C. and Marx, B. D. (1996), Flexible smoothing with B-splines and penalties, Statistical
Science 11(2), 89-121; Currie, I. D., Durban, M. and Eilers, P. H. C. (2004), Smoothing and
forecasting mortality rates, Statistical Modelling 4(4), 279-298; Li, N. and Lee, R. (2005),
Coherent mortality forecasts for a group of populations, Demography 42(3), 575-594.
"""
import numpy as np
from scipy.interpolate import BSpline

DEGREE = 3
AGE_STEP = 5
LAMBDAS = np.logspace(-2, 6, 9)


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def knot_vector(start, stop, step, degree):
    interior = np.arange(start + step, stop, step, dtype=float)
    return np.concatenate([
        np.repeat(np.float64(start), degree + 1),
        interior,
        np.repeat(np.float64(stop), degree + 1),
    ])


def basis(x, knots):
    return BSpline.design_matrix(np.asarray(x, dtype=float), knots, DEGREE).toarray()


def choose_lambda(logm, gram, pen, age_basis):
    n_years = logm.shape[0]
    nobs = n_years * age_basis.shape[0]
    best = None
    for lam in LAMBDAS:
        system = gram + lam * pen
        try:
            edf = np.trace(np.linalg.solve(system, gram))
        except np.linalg.LinAlgError:
            continue
        total_edf = n_years * edf
        if not np.isfinite(edf) or total_edf >= nobs - 1:
            continue
        coef = np.linalg.solve(system, age_basis.T @ logm.T)
        rss = np.sum((logm - (age_basis @ coef).T) ** 2)
        gcv = nobs * rss / (nobs - total_edf) ** 2
        if best is None or gcv <= best[0]:
            best = (gcv, lam)
    if best is None:
        return LAMBDAS[len(LAMBDAS) // 2]
    return best[1]


def forecast(history, horizon):
    ages = np.asarray(history.ages, dtype=float)
    age_basis = basis(ages, knot_vector(ages[0], ages[-1], AGE_STEP, DEGREE))
    gram = age_basis.T @ age_basis
    second = np.diff(np.eye(age_basis.shape[1]), n=2, axis=0)
    pen = second.T @ second
    by_sex = {}
    for (geo, sex), m in history.series.items():
        by_sex.setdefault(sex, []).append((geo, log_rates(m)))
    out = {}
    steps = np.arange(1, horizon + 1, dtype=float)
    for sex, rows in by_sex.items():
        average = np.mean([logm for _, logm in rows], axis=0)
        lam = choose_lambda(average, gram, pen, age_basis)
        system = gram + lam * pen
        fitted = []
        for geo, logm in rows:
            coef = np.linalg.solve(system, age_basis.T @ logm.T)
            fitted.append((geo, coef))
        common = np.mean([coef for _, coef in fitted], axis=0)
        drift = (common[:, -1] - common[:, 0]) / (common.shape[1] - 1)
        change = np.outer(drift, steps)
        for geo, coef in fitted:
            future = coef[:, -1:] + change
            out[(geo, sex)] = np.exp((age_basis @ future).T)
    return out
