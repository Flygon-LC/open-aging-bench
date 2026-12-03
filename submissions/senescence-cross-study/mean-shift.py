"""Mean shift: predict the average senescence response of every GSE130727 training model, ignoring which cell type
and trigger the held-out model has. It is the reference every other method has to beat, and the baseline
CellGemma's model card reports against (Google DeepMind, 2026). It captures the part of senescence that is
shared across cell types and triggers (Casella et al., Nucleic Acids Res. 2019) and nothing else, so it
scores exactly 0 on the residual measure."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
