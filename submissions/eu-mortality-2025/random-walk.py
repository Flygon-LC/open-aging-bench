"""Random walk (naive) baseline: every age's death rate stays at its last observed value.

For each population and age, the forecast for every future year is the death rate observed in the origin
year (or the most recent year with a value). It assumes no improvement at all, so it is the floor any
real method must clear; mortality has fallen almost every decade in these countries, so it is biased high.
"""
import numpy as np


def forecast(history, horizon):
    out = {}
    for key, m in history.series.items():
        last = m[-1].copy()
        for i in range(len(m) - 2, -1, -1):  # fill a missing value from the latest year that has one
            gaps = ~np.isfinite(last)
            if not gaps.any():
                break
            last[gaps] = m[i][gaps]
        last = np.where(np.isfinite(last) & (last > 0), last, 1e-5)
        out[key] = np.tile(last, (horizon, 1))
    return out
