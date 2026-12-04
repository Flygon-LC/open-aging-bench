"""Mean shift: predict the average change, against the wild-type cybrid, of every training heteroplasmy
level (and of the rho0 line, which has no mtDNA), ignoring how much mutant mtDNA the held-out line
carries. It is the reference every other method has to beat and the baseline CellGemma's model card
reports against (Google DeepMind, 2026). The task is ranked on the residual, on which it scores 0."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
