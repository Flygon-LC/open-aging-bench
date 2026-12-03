"""Predict the training median chronological age for every held-out sample.

The training ages are the 365 included whole-blood controls in GSE41037, and the test rows are
the 93 women in GSE20236. The median is fit on train_y only. Probe values in train_x and test_x
are ignored. This is a baseline for a chronological-age readout, not a diagnosis and not
medical advice.
"""
import pandas as pd


def forecast(train_x, train_y, test_x):
    med = float(train_y["age_years"].median())
    return pd.DataFrame({"age_years": med}, index=test_x.index)
