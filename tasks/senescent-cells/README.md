# `senescent-cells`: predict held-out senolytic activity

**Where this sits.** Death-resistant cells, including senescent cells, are the fourth of the seven
SENS damage classes in [ROADMAP.md](../../ROADMAP.md). This task scores whether a method can tell
compounds that reduced senescent-cell viability in a published screen from compounds that did not.
It is a research score on those published labels. It is not a suggestion of what a person should take.

**The repair question.** From the compound features of a screen, predict the held-out senolytic label.
The label is 1 when the source table marks the compound senolytic and 0 otherwise.

**The score.** Balanced mean absolute error. For a forecast that gives each scored compound a
probability in [0, 1], take the mean absolute error on the scored senolytic compounds and the mean
absolute error on the scored non-senolytic compounds, then average those two numbers. Lower is better.
A forecast of 0 for every compound scores 0.5. A perfect forecast scores 0. A new best must beat the
current best by at least 1% (relative).

## The split

The sandbox sees every compound's 200 numeric features. It sees the senolytic label only for compounds
whose name fails the holdout rule. A compound is scored when the first byte of SHA-256 of its name,
interpreted as an integer, is divisible by 5. Those labels are not in the input. There are 2,523
compounds: 2,014 for training (40 senolytic) and 509 scored (18 senolytic).

## The interface

One file, `submissions/senescent-cells/<slug>.py`, with a module docstring of at least 200 characters:

```python
def forecast(history, horizon):
    # history.features   list of 200 feature names
    # history.ids_train, history.x_train, history.y_train
    #     training compounds; y_train is 0 or 1
    # history.ids_score, history.x_score
    #     scored compounds; no labels
    # return  {id: probability in [0, 1]} for every id in history.ids_score
```

`horizon` is 1 and is unused. Allowed imports are the same as the other tasks (`bench/lint.py`).
Seed any randomness. Limits: 120 s, 2 GB, 40 KB of source.

Start from `tools/oab.sh new senescent-cells <slug>`.

## The data

Smer-Barreto and colleagues, training table `list_of_compounds_for_training.csv`, Zenodo
[10.5281/zenodo.7870357](https://doi.org/10.5281/zenodo.7870357), licence CC BY 4.0. The snapshot is
`data/senolytics/smer-barreto-2023-train.csv.gz`, pinned in `data/SOURCES.json`. The paper is
Smer-Barreto et al., Nature Communications, 2023
([doi:10.1038/s41467-023-39120-1](https://doi.org/10.1038/s41467-023-39120-1)).

The table's `senolytic` column is the label. `Library`, `Source` and `SMILES` are not given to the
method. The 200 remaining columns are the features, in the order of `history.features`.

## A place to start

The training labels are unbalanced: 40 of 2,014 training compounds are senolytic. Predicting the
training positive rate for every scored compound is a baseline. A method has to beat that on the
balanced error, using only the features and the training labels.
