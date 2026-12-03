"""Mean shift: predict the average change, from early to late culture, of every other fibroblast line
in the Cellular Lifespan Study (Sturm et al., Sci. Data 2022), healthy and SURF1-mutant alike. It assumes
every line ages the same way in culture, the reference every other method has to beat, and the baseline
CellGemma's model card reports against (Google DeepMind, 2026). It scores exactly 0 on the residual."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
