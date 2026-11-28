"""Age P-spline, with the spline coefficients extrapolated at a constant rate.

Each year of log death rates is smoothed across age by a cubic P-spline. The basis has a knot every
five years, and a second-difference penalty pulls the coefficients toward a straight line in age.
The penalty weight is chosen separately for each population by generalised cross-validation on the
observed years, from nine powers of ten between one hundredth and one million. That grid was fixed
before any scored year was examined. The smoothed curve is the spline basis times a coefficient
vector. Those coefficients are extrapolated as a random walk with drift: the last vector minus the
first, divided by the number of steps. The forecast leaves from the last smoothed curve. Populations
are not pooled. This is the age-smoothing half of the mortality P-spline; time is the coefficient
drift rather than a second penalised basis. References: Eilers, P. H. C. and Marx, B. D. (1996),
Flexible smoothing with B-splines and penalties, Statistical Science 11(2), 89-121; Currie, I. D.,
Durban, M. and Eilers, P. H. C. (2004), Smoothing and forecasting mortality rates, Statistical
Modelling 4(4), 279-298.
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


def forecast(history, horizon):
    ages = np.asarray(history.ages, dtype=float)
    age_basis = basis(ages, knot_vector(ages[0], ages[-1], AGE_STEP, DEGREE))
    gram = age_basis.T @ age_basis
    second = np.diff(np.eye(age_basis.shape[1]), n=2, axis=0)
    pen = second.T @ second
    n_age = age_basis.shape[0]
    steps = np.arange(1, horizon + 1)
    out = {}
    for key, m in history.series.items():
        logm = log_rates(m)
        n_years = logm.shape[0]
        nobs = n_years * n_age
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
                best = (gcv, coef)
        coef = best[1]
        drift = (coef[:, -1] - coef[:, 0]) / (n_years - 1)
        future = coef[:, -1:] + np.outer(drift, steps)
        out[key] = np.exp((age_basis @ future).T)
    return out
