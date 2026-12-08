"""Age-adjusted myofiber shares, anchored at the training median.

The four columns are the published immunofluorescence percentages from the human skeletal
muscle aging atlas (Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3). On the
training donors the MYH7 share is the one with a steady age slope, so the method keeps each
column's training median and moves only that share by its ordinary-least-squares slope times
the distance from the training mean age. Shares are then clipped at zero and rescaled to 100.
Every coefficient is fit on the seven training donors. This is a composition readout, not a
measurement of any person and not medical advice.
"""
import numpy as np
import pandas as pd


def forecast(train_x, train_y, test_x):
    med = train_y.median(numeric_only=True).to_numpy(dtype=float)
    age = train_x["age_years"].to_numpy(dtype=float)
    myh7 = train_y["MYH7"].to_numpy(dtype=float)
    slope = float(np.polyfit(age, myh7, 1)[0])
    center = float(age.mean())
    columns = list(train_y.columns)
    slow = columns.index("MYH7")
    rows = []
    for years in test_x["age_years"].to_numpy(dtype=float):
        pred = med.copy()
        pred[slow] = pred[slow] + slope * (float(years) - center)
        pred = np.maximum(pred, 0.0)
        total = float(pred.sum())
        if total > 0:
            pred = pred * (100.0 / total)
        rows.append(pred)
    return pd.DataFrame(rows, index=test_x.index, columns=columns)
