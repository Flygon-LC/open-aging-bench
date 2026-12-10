"""Slow-fiber share by least absolute deviations against inverse age, and MYH1 from its largest gap.

The four columns are the published immunofluorescence percentages from the human skeletal muscle
aging atlas (Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3). The score is a mean
absolute error, so the MYH7 line is chosen the same way: among the lines through two training
donors in the plane of 1/age and MYH7, take the one with the smallest sum of absolute residuals.
MYH1 is not a line. Most training values sit together and two sit far above them, so the method
sorts those values, cuts at the largest gap, and uses the median of the side with more donors.
MYH2 and the hybrid column stay at their training medians. Every coefficient is fit on the
training donors. This is a composition readout, not a measurement of any person and not medical
advice.
"""
import numpy as np
import pandas as pd


def _larger_gap_side(values):
    ordered = np.sort(np.asarray(values, dtype=float))
    if ordered.size == 0:
        return 0.0
    if ordered.size == 1:
        return float(ordered[0])
    cut = int(np.argmax(np.diff(ordered))) + 1
    lower = ordered[:cut]
    upper = ordered[cut:]
    side = lower if lower.size >= upper.size else upper
    return float(np.median(side))


def _lad_line(feature, target):
    feature = np.asarray(feature, dtype=float)
    target = np.asarray(target, dtype=float)
    best = None
    for i in range(feature.size):
        for j in range(i + 1, feature.size):
            if feature[j] == feature[i]:
                continue
            slope = (target[j] - target[i]) / (feature[j] - feature[i])
            intercept = target[i] - slope * feature[i]
            loss = float(np.abs(target - (intercept + slope * feature)).sum())
            if best is None or loss < best[0]:
                best = (loss, float(slope), float(intercept))
    return best[1], best[2]


def forecast(train_x, train_y, test_x):
    med = train_y.median(numeric_only=True)
    age = train_x["age_years"].to_numpy(dtype=float)
    myh7 = train_y["MYH7"].to_numpy(dtype=float)
    slope, intercept = _lad_line(1.0 / age, myh7)
    myh1 = _larger_gap_side(train_y["MYH1"].to_numpy(dtype=float))
    columns = list(train_y.columns)
    slow = columns.index("MYH7")
    fast = columns.index("MYH1")
    rows = []
    for years in test_x["age_years"].to_numpy(dtype=float):
        pred = med.to_numpy(dtype=float).copy()
        years = float(years)
        if years > 0.0:
            pred[slow] = intercept + slope / years
        pred[fast] = myh1
        rows.append(pred)
    return pd.DataFrame(rows, index=test_x.index, columns=columns)
