"""Predict each held-out donor's myofiber-type percentages by the training median of that type.

The four columns are the published immunofluorescence shares from the human skeletal muscle
aging atlas (Nature Aging, 15 April 2024, doi:10.1038/s43587-024-00613-3). The median is the
constant that minimizes absolute error on the seven training donors. Age is ignored. This is a
baseline for a composition readout, not a measurement of any person and not medical advice.
"""
import pandas as pd


def forecast(train_x, train_y, test_x):
    med = train_y.median(numeric_only=True)
    return pd.DataFrame({c: med[c] for c in train_y.columns}, index=test_x.index)
