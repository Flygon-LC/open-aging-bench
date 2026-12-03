"""Shared traits: a weighted average of the training models' senescence responses, weighted by how much
of the held-out model's description they share. Weight = 1 + 2 if same cell line + 1 if same cell type
(fibroblast or endothelial) + 2 if same trigger (ionizing radiation, replicative exhaustion, doxorubicin,
oncogenic RAS). The idea, from Casella et al. (Nucleic Acids Res. 2019) and Hernandez-Segura et al.
(Curr. Biol. 2017), is that the senescent program depends both on the cell of origin and on what pushed
the cell into senescence. Uses no expression data from the held-out model."""
import numpy as np


def predict(train, target):
    w = np.array([1.0 + 2.0 * (m["cell_line"] == target.cell_line) + 1.0 * (m["cell_type"] == target.cell_type)
                  + 2.0 * (m["inducer"] == target.inducer) for m in train.models])
    return (w[:, None] * train.lfc).sum(axis=0) / w.sum()
