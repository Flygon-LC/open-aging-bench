"""Cairns-Blake-Dowd two-factor line on ages 60 through 84, added to the last logit.

Cairns, Blake and Dowd write the logit of the death probability as a straight line in age.
The line has a level and a slope, and both move through time. Their calibration starts at
age 60. This series stops at age 84, so the fit uses ages 60 through 84. The death
probability is the life-table value q = m / (1 + m/2). For each population and each year,
ordinary least squares gives the logit at the mean age in that window and the slope against
age. Both series use the whole history. Each is extrapolated as a random walk with drift,
the last value minus the first, divided by the number of steps. The forecast does not leave
from the fitted line. It starts from the last observed logit and adds the level drift plus
the slope drift times the centered age, then converts back to a death rate. Ages under 60
keep the last observed death rate. A zero or a gap is filled with that age's mean positive
rate before the fit. Each population is fit only on its own history. The age window and the
drift were fixed before looking at any scored year. Reference: Cairns, A. J. G., Blake, D.
and Dowd, K. (2006), A two-factor model for stochastic mortality with parameter uncertainty:
theory and calibration, Journal of Risk and Insurance 73(4), 687-718.
"""
import numpy as np

AGE0 = 60


def positive_rates(m):
    filled = np.where(np.isfinite(m) & (m > 0), m, np.nan)
    col = np.nanmean(filled, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(filled))
    return np.where(np.isfinite(filled), filled, col)


def mx_to_q(m):
    return m / (1.0 + 0.5 * m)


def q_to_mx(q):
    return q / (1.0 - 0.5 * q)


def logit(q):
    return np.log(q / (1.0 - q))


def expit(z):
    out = np.empty_like(z, dtype=float)
    pos = z >= 0.0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    out[~pos] = np.exp(z[~pos]) / (1.0 + np.exp(z[~pos]))
    return out


def forecast(history, horizon):
    ages = np.asarray(history.ages)
    old = ages >= AGE0
    xc = ages[old].astype(float)
    xc = xc - xc.mean()
    denom = np.dot(xc, xc)
    steps = np.arange(1, horizon + 1, dtype=float)
    out = {}
    for key, m in history.series.items():
        rates = positive_rates(m)
        y = logit(mx_to_q(rates[:, old]))
        level = y.mean(axis=1)
        slope = ((y - level[:, None]) @ xc) / denom
        d_level = (level[-1] - level[0]) / (len(level) - 1)
        d_slope = (slope[-1] - slope[0]) / (len(slope) - 1)
        change = np.outer(steps, d_level + d_slope * xc)
        fc = np.repeat(rates[-1][None, :], horizon, axis=0)
        fc[:, old] = q_to_mx(expit(y[-1] + change))
        out[key] = fc
    return out
