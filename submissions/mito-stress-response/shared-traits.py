"""Shared traits: a weighted average of the training models' responses, weighted by how much of the
held-out model's description they share. Weight = 1 + 2 if same donor cell line (never true here, since
the whole donor is held out) + 1 if same cell type + 2 if same stress (oligomycin, which inhibits ATP
synthase, or mitoNUITs, which block pyruvate, fatty-acid and glutamine entry into mitochondria; Sturm et
al., Sci. Data 2022). In effect: the other donors' response to the same stress, shrunk toward the
response to the other stress. Uses no expression data from the held-out model."""
import numpy as np


def predict(train, target):
    w = np.array([1.0 + 2.0 * (m["cell_line"] == target.cell_line) + 1.0 * (m["cell_type"] == target.cell_type)
                  + 2.0 * (m["inducer"] == target.inducer) for m in train.models])
    return (w[:, None] * train.lfc).sum(axis=0) / w.sum()
