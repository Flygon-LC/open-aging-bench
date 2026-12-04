"""Latest day: copy the change at the latest training day of the etoposide time course (day 4 for the
day-7 fold, day 7 for the day-10 fold). The premise is that after a few days the senescent program is
largely set, so the most recent state is the best guess of the next one (DNA damage response first,
then cell-cycle arrest and the secretory phenotype; Wechter et al., Aging 2023)."""
import numpy as np


def predict(train, target):
    timed = [(m["dose"], k) for k, m in enumerate(train.models) if m["dose"] is not None]
    return train.lfc[max(timed)[1]]
