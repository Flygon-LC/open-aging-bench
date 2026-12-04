"""Linear in log time: fit each gene's change against log(day) over the training days of the etoposide
time course by least squares, and evaluate the line at the held-out day. Many damage responses ramp up
quickly and then slow, which a straight line in log time captures to first order. Replicative and
irradiation-induced senescence have no day and are not used."""
import numpy as np


def predict(train, target):
    rows = [(np.log(m["dose"]), train.lfc[k]) for k, m in enumerate(train.models) if m["dose"] is not None]
    x = np.array([r[0] for r in rows])
    Y = np.array([r[1] for r in rows])
    A = np.vstack([np.ones_like(x), x]).T
    coef, *_ = np.linalg.lstsq(A, Y, rcond=None)
    return coef[0] + coef[1] * np.log(target.dose)
