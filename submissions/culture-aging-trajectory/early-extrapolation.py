"""Early extrapolation: start from the training lines' average early-to-late change, then add the
held-out line's own direction of travel over its early time points. The early samples are ordered by
day; their trend (the last early sample minus the first, in log2(CPM+1)) is regressed on the late change
across the training lines, gene by gene through one shared slope, and that slope scales the held-out
line's early trend. The premise of ladder rung 2: where a cell's state is heading late is partly visible
in where it was already moving early. Uses only the held-out line's early samples."""
import numpy as np


def early_trend(X, rows):
    return X[rows[-1]] - X[rows[0]]


def predict(train, target):
    base = train.lfc.mean(axis=0)
    trends, resid = [], []
    for k, m in enumerate(train.models):
        rows = [i for i, s in enumerate(train.samples) if s["model"] == m["model"] and s["role"] == "control"]
        trends.append(early_trend(train.X, rows))
        resid.append(train.lfc[k] - base)
    t, r = np.concatenate(trends), np.concatenate(resid)
    slope = float(t @ r / (t @ t)) if t @ t > 0 else 0.0
    own = target.controls[-1] - target.controls[0]
    return base + slope * own
