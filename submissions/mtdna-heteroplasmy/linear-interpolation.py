"""Linear interpolation: interpolate each gene's change linearly in mutant mtDNA fraction between the
two training cybrids that bracket the held-out fraction (the nearest below and above), with the 0%
wild-type line as a change of zero. Outside the training range it copies the nearest level. It assumes the
nuclear response grows smoothly with heteroplasmy, the null hypothesis that Picard et al. (PNAS 2014)
argue against. The rho0 line is ignored."""
import numpy as np


def predict(train, target):
    pts = [(0.0, np.zeros(train.lfc.shape[1]))] + [(m["dose"], train.lfc[k]) for k, m in enumerate(train.models) if m["dose"] is not None]
    pts.sort(key=lambda p: p[0])
    lo = max((p for p in pts if p[0] <= target.dose), key=lambda p: p[0], default=pts[0])
    hi = min((p for p in pts if p[0] >= target.dose), key=lambda p: p[0], default=pts[-1])
    if hi[0] == lo[0]:
        return lo[1]
    f = (target.dose - lo[0]) / (hi[0] - lo[0])
    return (1 - f) * lo[1] + f * hi[1]
