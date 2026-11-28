"""REPLACE THIS: describe the method (what it fits, how it extrapolates, references)."""
import numpy as np


def forecast(history, horizon):
    """history.series: {(geo, sex): array (n_years, n_ages) of death rates m_x, nan = missing};
    history.years, history.ages, history.origin. Return {(geo, sex): array (horizon, n_ages)}, all > 0."""
    out = {}
    for key, m in history.series.items():
        last = np.where(np.isfinite(m[-1]) & (m[-1] > 0), m[-1], 1e-5)
        out[key] = np.tile(last, (horizon, 1))  # start here: this is the random-walk baseline
    return out
