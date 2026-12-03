"""Control similarity: weight each training model's response by how closely its untreated cells resemble
the held-out donor's untreated cells. Similarity is the Pearson correlation of mean log2(CPM+1) control
profiles; weights are a softmax of that correlation with temperature 0.01. The premise is that cells that
start in a similar state respond to a mitochondrial stress in a similar way. It ignores which stress was
applied, which is why it barely beats the mean shift here: the donors' control cells are all fibroblasts
and look alike. It uses the held-out donor's measured controls but never its treated samples."""
import numpy as np


def predict(train, target):
    tc = target.controls.mean(axis=0)
    sims = []
    for m in train.models:
        rows = [i for i, s in enumerate(train.samples) if s["model"] == m["model"] and s["role"] == "control"]
        sims.append(np.corrcoef(tc, train.X[rows].mean(axis=0))[0, 1])
    sims = np.array(sims)
    w = np.exp((sims - sims.max()) / 0.01)
    return (w[:, None] * train.lfc).sum(axis=0) / w.sum()
