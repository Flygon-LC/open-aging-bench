"""Same condition: average the early-to-late change of the training lines that share the held-out line's
condition (healthy, or carrying SURF1 mutations, a complex IV assembly defect; Sturm et al., Commun.
Biol. 2023, report that the SURF1 lines age faster and spend more energy), weighted 3 to 1 against the
lines of the other condition. The premise is that a mitochondrial defect changes how a cell's state
moves over its replicative life. Uses no expression data from the held-out line."""
import numpy as np


def predict(train, target):
    w = np.array([3.0 if m["cell_type"] == target.cell_type else 1.0 for m in train.models])
    return (w[:, None] * train.lfc).sum(axis=0) / w.sum()
