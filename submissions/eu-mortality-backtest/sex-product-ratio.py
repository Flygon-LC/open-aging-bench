"""Product-ratio forecast of the two sexes in each country.

Women and men in one country share a mortality level and a gap. This method follows the product-ratio
idea of Hyndman, Booth and Yasmeen (2013), which is the sex-coherent case of Li and Lee (2005). For
each country it averages the male and female log death rates (the product) and subtracts them (the
ratio, female minus male). Each of those two curves is a Lee-Carter series: subtract the mean age
profile, take the first singular vectors, and rescale so the age weights sum to 1. Both time indices
are extrapolated as a random walk with drift, the last value minus the first, divided by the number
of steps. The forecast starts from the last observed log death rate of that sex, then adds the
product's drift and half of the ratio's drift, with opposite signs for women and men. Countries are
not pooled with each other, and the age pattern is not smoothed. A country with only one sex falls
back to the same Lee-Carter step on that series alone. Every parameter comes from years up to the
origin. References: Hyndman, R. J., Booth, H. and Yasmeen, F. (2013), Coherent mortality forecasting:
the product-ratio method with functional time series models, Demography 50(1), 261-283; Li, N. and
Lee, R. (2005), Coherent mortality forecasts for a group of populations, Demography 42(3), 575-594.
"""
import numpy as np


def log_rates(m):
    logm = np.log(np.where(np.isfinite(m) & (m > 0), m, np.nan))
    col = np.nanmean(logm, axis=0)
    col = np.where(np.isfinite(col), col, np.nanmean(logm))
    return np.where(np.isfinite(logm), logm, col)


def factor(logm):
    centre = logm.mean(axis=0)
    u, s, vt = np.linalg.svd(logm - centre, full_matrices=False)
    b, k = vt[0], u[:, 0] * s[0]
    scale = b.sum()
    if not np.isfinite(scale) or abs(scale) < 1e-8:
        return np.zeros_like(centre), np.zeros(logm.shape[0])
    return b / scale, k * scale


def drift_of(k):
    return (k[-1] - k[0]) / (len(k) - 1)


def forecast(history, horizon):
    by_geo = {}
    for (geo, sex), m in history.series.items():
        by_geo.setdefault(geo, {})[sex] = log_rates(m)
    out, steps = {}, np.arange(1, horizon + 1)
    for geo, sexes in by_geo.items():
        if "F" in sexes and "M" in sexes:
            female, male = sexes["F"], sexes["M"]
            b_product, k_product = factor(0.5 * (female + male))
            b_ratio, k_ratio = factor(female - male)
            change_product = b_product * drift_of(k_product)
            change_ratio = b_ratio * drift_of(k_ratio)
            out[(geo, "F")] = np.exp(female[-1] + np.outer(steps, change_product + 0.5 * change_ratio))
            out[(geo, "M")] = np.exp(male[-1] + np.outer(steps, change_product - 0.5 * change_ratio))
        else:
            for sex, logm in sexes.items():
                b, k = factor(logm)
                out[(geo, sex)] = np.exp(logm[-1] + np.outer(steps, b * drift_of(k)))
    return out
