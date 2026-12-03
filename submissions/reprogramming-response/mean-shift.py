"""Mean shift: predict the average response of the other donors' transiently reprogrammed fibroblasts
(maturation phase transient reprogramming with OSKM, then 4-5 weeks without it; Gill et al., eLife 2022),
over every reprogramming length. It is the reference every other method has to beat and the baseline
CellGemma's model card reports against (Google DeepMind, 2026). It assumes the response does not depend on
the donor, so it scores exactly 0 on the residual measure."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
