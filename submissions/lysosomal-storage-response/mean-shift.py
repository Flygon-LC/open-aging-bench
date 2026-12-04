"""Mean shift: predict the average response of every training model (the other donors after 14 days of
sucrose loading, and where available the 2-day loading and the loading with beta-glucosidase inhibitors;
Samarani et al., FASEB J. 2018), ignoring how long the held-out donor was loaded. It is the reference
every other method has to beat and the baseline CellGemma's model card reports against (Google DeepMind,
2026). It scores exactly 0 on the residual."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
