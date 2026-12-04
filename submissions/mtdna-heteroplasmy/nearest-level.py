"""Nearest level: copy the response of the training cybrid whose mutant mtDNA fraction is closest to the
held-out one (ties go to the lower fraction). It assumes the nuclear response to m.3243A>G changes in
discrete states, as Picard et al. (PNAS 2014) report: lines with similar heteroplasmy share a state. The
rho0 line, which has no mtDNA and no heteroplasmy value, is ignored."""
import numpy as np


def predict(train, target):
    best, gap = None, None
    for k, m in enumerate(train.models):
        if m["dose"] is None:
            continue
        d = abs(m["dose"] - target.dose)
        if gap is None or d < gap or (d == gap and m["dose"] < train.models[best]["dose"]):
            best, gap = k, d
    return train.lfc[best]
