"""Mean shift: predict the average change of every training model (days 1, 2 and 4 of etoposide, or up
to day 7 for the day-10 fold, plus replicative and irradiation-induced senescence of the same WI-38 cells;
Wechter et al., Aging 2023), ignoring how far into the time course the held-out day is. It is the reference
every other method has to beat. The task is ranked on the residual, on which it scores 0."""
import numpy as np


def predict(train, target):
    return train.lfc.mean(axis=0)
