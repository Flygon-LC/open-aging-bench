"""Same condition: average only the training models with the held-out model's exact treatment and
duration (sucrose alone, 14 days), i.e. the other donors' response to the same lysosomal load, and fall
back to every model if none match. Sucrose accumulates in lysosomes because human cells cannot digest it
(Samarani et al., FASEB J. 2018); the premise is that the response to the same load is shared between
people, while a shorter load or added enzyme inhibitors change it."""
import numpy as np


def predict(train, target):
    rows = [k for k, m in enumerate(train.models) if m["inducer"] == target.inducer and m["dose"] == target.dose]
    return train.lfc[rows].mean(axis=0) if rows else train.lfc.mean(axis=0)
