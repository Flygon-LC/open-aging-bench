"""REPLACE THIS: describe the method (what it fits, which training columns it uses, references)."""
import pandas as pd


def forecast(train_x, train_y, test_x):
    """train_x, train_y and test_x are DataFrames indexed by id. Return train_y's columns for every test row."""
    med = train_y.median(numeric_only=True)
    return pd.DataFrame({c: med[c] for c in train_y.columns}, index=test_x.index)
