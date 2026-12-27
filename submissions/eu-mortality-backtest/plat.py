"""Plat age-period factors on ages 20 through 84, added to the last observed logit.

Plat writes the logit of the death probability as a fixed age profile plus three time factors:
a level, a slope in age, and a second slope that applies only below the mean age. The published
model also has a cohort term. That term is left out here, so this is the age-period part only.
The fit starts at age 20, as in the paper, and this series ends at age 84. The death probability
is the life-table value q = m / (1 + m/2). For each population, the age profile is the mean logit
over the observed years. Each year, ordinary least squares then fits the level and the two slopes
to what remains. The three series use the whole history. Each is extrapolated as a random walk
with drift, the last value minus the first, divided by the number of steps. The forecast does not
leave from the fitted curve. It starts from the last observed logit and adds that drift. Ages
under 20 keep the last observed death rate. A zero or a gap is filled with that age's mean
positive rate before the fit. Each population is fit only on its own history. The age window and
the drift were fixed before looking at any scored year. Reference: Plat, R. (2009), On stochastic
mortality modeling, Insurance: Mathematics and Economics 45(3), 393-404.
"""
import numpy as np

AGE0 = 20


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
    use = ages >= AGE0
    x = ages[use].astype(float)
    slope = x.mean() - x
    kink = np.maximum(slope, 0.0)
    design = np.column_stack((np.ones(x.size), slope, kink))
    steps = np.arange(1, horizon + 1, dtype=float)
    out = {}
    for key, m in history.series.items():
        rates = positive_rates(m)
        y = logit(mx_to_q(rates[:, use]))
        coef, *_ = np.linalg.lstsq(design, (y - y.mean(axis=0)).T, rcond=None)
        coef = coef.T
        drift = (coef[-1] - coef[0]) / (len(coef) - 1)
        change = np.outer(steps, drift[0] + drift[1] * slope + drift[2] * kink)
        fc = np.repeat(rates[-1][None, :], horizon, axis=0)
        fc[:, use] = q_to_mx(expit(y[-1] + change))
        out[key] = fc
    return out
