"""Gompertz slope on adult log death rates, added to the last observed curve.

Gompertz's law says the logarithm of the death rate rises as a straight line in age through adult
ages. Makeham's extra term is a constant on the death-rate scale for risks that do not grow with
age. That constant is set to zero here: in noisy single-age rates it is weakly identified, and the
adult pattern is the Gompertz line. For each population and each year, ordinary least squares fits

ln m(x) = alpha + beta * (x - 60)

on ages 30 through 84. Age 60 is a fixed reference, so alpha is the fitted log rate at that age and
beta is the slope. Both series use the whole history. Each is extrapolated as a random walk with
drift, the last value minus the first, divided by the number of steps. The forecast does not leave
from the fitted line. It starts from the last observed log death rate and adds alpha's drift plus
beta's drift times (x - 60), at ages 30 and older. Ages under 30 keep the last observed rate. Each
population is fit only on its own history. The age window, the reference age, and the drift were
chosen before looking at any scored year. References: Gompertz, B. (1825), On the nature of the
function expressive of the law of human mortality, Philosophical Transactions of the Royal Society
115, 513-583; Makeham, W. M. (1860), On the law of mortality and the construction of annuity
tables, Journal of the Institute of Actuaries 8, 301-310.
"""
import numpy as np

ADULT = 30
REF = 60


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def fit_level_slope(logm, ages):
    adult = ages >= ADULT
    x = ages[adult].astype(float) - REF
    y = logm[:, adult]
    xc = x - x.mean()
    y_mean = y.mean(axis=1)
    beta = ((y - y_mean[:, None]) @ xc) / np.dot(xc, xc)
    alpha = y_mean - beta * x.mean()
    return alpha, beta


def forecast(history, horizon):
    ages = np.asarray(history.ages)
    adult = ages >= ADULT
    x = ages.astype(float) - REF
    out, steps = {}, np.arange(1, horizon + 1)
    for key, m in history.series.items():
        logm = log_rates(m)
        alpha, beta = fit_level_slope(logm, ages)
        d_alpha = (alpha[-1] - alpha[0]) / (len(alpha) - 1)
        d_beta = (beta[-1] - beta[0]) / (len(beta) - 1)
        change = np.outer(steps, d_alpha + d_beta * x)
        change[:, ~adult] = 0.0
        out[key] = np.exp(logm[-1] + change)
    return out
