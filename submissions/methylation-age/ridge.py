"""Ridge regression of chronological age on the 32 public methylation probes.

Each probe is standardized with the training cohort's mean and standard deviation (GSE41037,
365 whole-blood controls). Age is centered on the training mean and fit by ridge regression
with a fixed penalty of one, the same settings as the local pilot in molecular/README.md. The
fitted weights are applied to the 93 held-out women in GSE20236. Every parameter comes from
train_x and train_y. This estimates chronological age; it is not a diagnosis and not medical
advice.
"""
import numpy as np
import pandas as pd


def forecast(train_x, train_y, test_x):
    mu = train_x.mean()
    sd = train_x.std(ddof=0).replace(0, 1)
    x = ((train_x - mu) / sd).to_numpy()
    y = train_y.loc[train_x.index, "age_years"].to_numpy(dtype=float)
    y_mean = y.mean()
    w = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (y - y_mean))
    pred = y_mean + ((test_x[train_x.columns] - mu) / sd).to_numpy() @ w
    return pd.DataFrame({"age_years": pred}, index=test_x.index)
