"""Slow-fiber share from inverse age, and the MYH1 share from the larger side of its largest gap.

The four columns are the published immunofluorescence percentages from the human skeletal muscle
aging atlas (Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3). On the training donors
the MYH7 share falls on a straight line against 1/age, so that column is an ordinary-least-squares
fit of that line. MYH1 does not: most training values sit together and two sit far above them, so
the ordinary median is pulled up by the pair. The method sorts the training MYH1 values, cuts at
the largest gap, and uses the median of the side with more donors. MYH2 and the hybrid column stay
at their training medians, the constants that minimize absolute error for those columns. Every
coefficient is fit on the training donors. This is a composition readout, not a measurement of any
person and not medical advice.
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


def forecast(train_x, train_y, test_x):
    med = train_y.median(numeric_only=True)
    age = train_x["age_years"].to_numpy(dtype=float)
    myh7 = train_y["MYH7"].to_numpy(dtype=float)
    slope, intercept = np.polyfit(1.0 / age, myh7, 1)
    myh1 = _larger_gap_side(train_y["MYH1"].to_numpy(dtype=float))
    columns = list(train_y.columns)
    slow = columns.index("MYH7")
    fast = columns.index("MYH1")
    rows = []
    for years in test_x["age_years"].to_numpy(dtype=float):
        pred = med.to_numpy(dtype=float).copy()
        years = float(years)
        if years > 0.0:
            pred[slow] = float(intercept) + float(slope) / years
        pred[fast] = myh1
        rows.append(pred)
    return pd.DataFrame(rows, index=test_x.index, columns=columns)
