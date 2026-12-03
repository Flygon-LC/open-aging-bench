"""REPLACE THIS: describe the method (what it learns from the training models, how it uses the held-out
model's controls and description, references)."""
import numpy as np


def predict(train, target):
    """train.X (n_samples, n_genes) log2(CPM+1); train.samples, train.models, train.lfc (n_models, n_genes);
    target.controls (n_controls, n_genes) and its cell_line, cell_type, tissue, inducer. Return (n_genes,)."""
    return train.lfc.mean(axis=0)  # start here: this is the mean-shift baseline
