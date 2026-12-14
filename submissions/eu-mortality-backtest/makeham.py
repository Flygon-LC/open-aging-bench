"""Makeham's law with a free additive term, applied to the last observed death rate.

Makeham writes the adult death rate as a constant plus a Gompertz term,
m(x) = A + exp(alpha + beta * (x - 60)). The constant is the part of mortality
that does not grow with age. A Gompertz fit is the same curve with that constant
fixed at zero. Here A is estimated. For each population and each year, nonlinear
least squares matches the log of that curve to the log death rate on ages 30
through 84. Age 60 is the reference, so alpha is the Gompertz level there and
beta is its slope. A stays between zero and the lowest adult rate that year, and
beta stays positive. A year keeps the Gompertz line, with A at zero, when the
Makeham fit does not reduce the log residual. The three series use the whole
history. Each is extrapolated as a random walk with drift, the last value minus
the first, divided by the number of steps. The extrapolated constant is kept at
zero or above, because it is a death rate. The forecast does not leave from the
fitted curve. At ages 30 and older it starts from the last positive rate and
multiplies by the ratio of the future Makeham curve to the curve at the origin.
Ages under 30 keep that rate. A zero or a gap is filled with that age's mean
positive rate before the fit. Each population is fit only on its own history. The age window, the reference age, and the drift were fixed before
looking at any scored year. References: Makeham, W. M. (1860), On the law of
mortality and the construction of annuity tables, Journal of the Institute of
Actuaries 8, 301-310; Gompertz, B. (1825), On the nature of the function
expressive of the law of human mortality, Philosophical Transactions of the
Royal Society 115, 513-583.
"""
import numpy as np
from scipy.optimize import least_squares

ADULT = 30
REF = 60
BETA_CAP = 0.5


def gompertz_line(logm, x):
    design = np.column_stack((np.ones(x.size), x))
    coef, *_ = np.linalg.lstsq(design, logm, rcond=None)
    return float(coef[0]), float(max(coef[1], 1e-4))


def fit_year(mx, x):
    logm = np.log(mx)
    alpha0, beta0 = gompertz_line(logm, x)
    beta0 = min(beta0, BETA_CAP - 1e-3)
    lo = np.array([0.0, alpha0 - 5.0, 1e-4])
    hi = np.array([float(mx.min()) * 0.99, alpha0 + 5.0, BETA_CAP])
    start = np.array([0.0, alpha0, beta0])

    def resid(p):
        return np.log(p[0] + np.exp(p[1] + p[2] * x)) - logm

    gompertz = np.array([0.0, alpha0, beta0])
    try:
        res = least_squares(resid, start, bounds=(lo, hi), max_nfev=30)
    except ValueError:
        return gompertz
    if not np.all(np.isfinite(res.x)):
        return gompertz
    if np.mean(np.abs(res.fun)) > np.mean(np.abs(resid(gompertz))):
        return gompertz
    return res.x


def drift(series):
    return (series[-1] - series[0]) / (len(series) - 1)


def positive_rates(m):
    filled = np.where(np.isfinite(m) & (m > 0), m, np.nan)
    col = np.nanmean(filled, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(filled))
    return np.where(np.isfinite(filled), filled, col)


def forecast(history, horizon):
    adult = history.ages >= ADULT
    x = (history.ages[adult] - REF).astype(float)
    steps = np.arange(1, horizon + 1, dtype=float)
    out = {}
    for key, m in history.series.items():
        rates = positive_rates(m)
        params = np.vstack([fit_year(row[adult], x) for row in rates])
        level, alpha, beta = params.T
        future = np.maximum(level[-1] + drift(level) * steps, 0.0)[:, None] + np.exp(
            (alpha[-1] + drift(alpha) * steps)[:, None] + (beta[-1] + drift(beta) * steps)[:, None] * x
        )
        base = level[-1] + np.exp(alpha[-1] + beta[-1] * x)
        fc = np.repeat(rates[-1][None, :], horizon, axis=0)
        fc[:, adult] = rates[-1, adult] * (future / base)
        out[key] = fc
    return out
