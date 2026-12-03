"""Control similarity: weight each training model's senescence response by how closely its control
(non-senescent) cells resemble the held-out model's control cells. Similarity is the Pearson correlation
of mean log2(CPM+1) control profiles; weights are a softmax of that correlation with temperature 0.01, so
the most similar cell state dominates. The premise is that cells that start in a similar state respond
to senescence triggers in a similar way, the same nearest-neighbour idea used as a reference in
perturbation-response benchmarks. It uses the held-out model's measured controls but never its
senescent samples."""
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
