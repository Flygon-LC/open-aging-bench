"""Slow-fiber share as a reciprocal function of age; the other types stay at their training median.

The four columns are the published immunofluorescence percentages from the human skeletal muscle
aging atlas (Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3). On the seven training
donors the MYH7 share rises with age, and the rise is steeper in the younger donors than in the
older ones. The method therefore fits an ordinary least-squares line of MYH7 against 1/age.
Rearranged, the share is an intercept plus a coefficient divided by age, so it keeps moving in
the same direction but flattens toward the intercept estimated from those donors. MYH1, MYH2 and
the hybrid column have no comparable age line, so each stays at its training median, the constant
that minimizes absolute error. Published rows are not all forced to sum to 100, and the prediction
is not rescaled. Every coefficient is fit on the training donors. This is a composition readout,
not a measurement of any person and not medical advice.
"""
import numpy as np
import pandas as pd


def forecast(train_x, train_y, test_x):
    med = train_y.median(numeric_only=True).to_numpy(dtype=float)
    age = train_x["age_years"].to_numpy(dtype=float)
    myh7 = train_y["MYH7"].to_numpy(dtype=float)
    slope, intercept = np.polyfit(1.0 / age, myh7, 1)
    columns = list(train_y.columns)
    slow = columns.index("MYH7")
    rows = []
    for years in test_x["age_years"].to_numpy(dtype=float):
        pred = med.copy()
        years = float(years)
        if years > 0.0:
            pred[slow] = float(intercept) + float(slope) / years
        rows.append(pred)
    return pd.DataFrame(rows, index=test_x.index, columns=columns)
