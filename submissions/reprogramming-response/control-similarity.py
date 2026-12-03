"""Control similarity: weight each training donor's reprogramming response by how closely its negative
control (mock-infected, same culture time) fibroblasts resemble the held-out donor's. Similarity is the
Pearson correlation of mean log2(RPM+1) control profiles; weights are a softmax with temperature 0.01, so
the most similar donor dominates. The premise is that donors whose cells start in a similar state respond
to transient OSKM expression in a similar way (Gill et al., eLife 2022, report donor-to-donor
differences in how far reprogramming goes). It never sees the held-out donor's reprogrammed samples."""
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
