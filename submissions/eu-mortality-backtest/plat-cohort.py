"""Plat's age-period factors plus a fixed cohort residual, on ages 20 through 84.

Plat writes the logit of the death probability as a fixed age profile, a level, a slope in
age, and a second slope that applies only below the mean age, plus a term for the year of
birth. The age-period part is fit first. The age profile is the mean logit over the observed
years, and ordinary least squares then fits the level and the two slopes to what remains.
The cohort term is the mean of what those factors leave, taken along each year of birth,
and it is held fixed. A birth year that has not been seen adds nothing. The three period
series use the whole history. Each is extrapolated as a random walk with drift, the last
value minus the first, divided by the number of steps. The fit starts at age 20, as in the
paper, and this series ends at age 84. The death probability is q = m / (1 + m/2). The
forecast does not leave from the fitted curve. It starts from the last observed logit, adds
the period drift, and adds the difference between the future cohort and the cohort at the
origin. Ages under 20 keep the last observed death rate. A zero or a gap is filled with
that age's mean positive rate before the fit. Each population is fit only on its own
history. The age window, the one-pass cohort mean, and the drift were fixed before looking
at any scored year. Reference: Plat, R. (2009), On stochastic mortality modeling,
Insurance: Mathematics and Economics 45(3), 393-404.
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


def cohort_means(resid, years, ages):
    totals, counts = {}, {}
    for t, year in enumerate(years):
        for j, age in enumerate(ages):
            birth = int(year) - int(age)
            totals[birth] = totals.get(birth, 0.0) + float(resid[t, j])
            counts[birth] = counts.get(birth, 0) + 1
    return {birth: totals[birth] / counts[birth] for birth in totals}


def forecast(history, horizon):
    ages = np.asarray(history.ages)
    use = ages >= AGE0
    x = ages[use].astype(float)
    slope = x.mean() - x
    kink = np.maximum(slope, 0.0)
    design = np.column_stack((np.ones(x.size), slope, kink))
    steps = np.arange(1, horizon + 1, dtype=float)
    origin = int(history.years[-1])
    out = {}
    for key, m in history.series.items():
        rates = positive_rates(m)
        y = logit(mx_to_q(rates[:, use]))
        coef, *_ = np.linalg.lstsq(design, (y - y.mean(axis=0)).T, rcond=None)
        coef = coef.T
        resid = y - y.mean(axis=0) - coef @ design.T
        gamma = cohort_means(resid, history.years, x)
        g_old = np.array([gamma.get(origin - int(age), 0.0) for age in x])
        drift = (coef[-1] - coef[0]) / (len(coef) - 1)
        delta = drift[0] + drift[1] * slope + drift[2] * kink
        fc = np.repeat(rates[-1][None, :], horizon, axis=0)
        for i, h in enumerate(steps):
            g_new = np.array([gamma.get(origin + int(h) - int(age), 0.0) for age in x])
            fc[i, use] = q_to_mx(expit(y[-1] + h * delta + (g_new - g_old)))
        out[key] = fc
    return out
