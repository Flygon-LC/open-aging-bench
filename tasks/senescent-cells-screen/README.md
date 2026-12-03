# senescent-cells-screen

Predict which held-out compounds clear senescent cells. This is a readout of death-resistant cells, the fourth of the seven SENS damage classes. It is not a treatment, and it is not medical advice. Nothing here says what a person should take.

## Data

Training table from Smer-Barreto et al., Nature Communications, 10 June 2023 ([doi:10.1038/s41467-023-39120-1](https://doi.org/10.1038/s41467-023-39120-1)), deposited CC BY 4.0 at Zenodo [10.5281/zenodo.7870357](https://doi.org/10.5281/zenodo.7870357). The file is `list_of_compounds_for_training.csv` (sha256 `2ec2ae71daac96ef120c08993fb0ddc07ea17cd08710551ba6869760e0ac0c50`, retrieved 2026-12-03), stored as `data/senescent-cells-screen/source.csv`. Rebuild with `python3 tools/prepare_senolytics.py`.

2,523 compounds. 58 are labeled senolytic. The authors' rule for that label was: keep at least 60% viability in normal cells and eliminate senescent cells for at least one cell line, one concentration, and one way of inducing senescence. The label is that published rule, not a new viability percentage measured for this bench.

Features are the compound name, the SMILES string, and the RDKit descriptors in the deposit. `Library` and `Source` are not features. In this file they identify the label, so a model that saw them would not be scoring the chemistry.

## Split

A compound is held out when `int(sha256(name).hexdigest(), 16) % 4 == 0`. That rule holds out 662 compounds, 21 of them senolytic. The other 1,861, including 37 senolytic compounds, are the training rows. Training labels are in `data/senescent-cells-screen/public/train-y.csv`. Held-out labels are only in `data/senescent-cells-screen/referee/truth.csv`, which the sandbox does not mount.

## Interface

`forecast(train_x, train_y, test_x)` receives three pandas DataFrames indexed by compound name. `train_y` has one column, `senolytic`, with values 0 or 1. Return a DataFrame with `test_x`'s index and a `senolytic` column, or an array of shape `(n_test, 1)`. Values must be finite. A value of 0.5 or above is called senolytic. The score is the balanced error: half of (missed senolytics plus false calls), each as a fraction of its own class. Lower is better. Calling every compound negative scores 0.5. A record must beat the best score by at least 1% relative.

## Pitfalls

The positives were mined from published screens, so the label is heterogeneous across cell types and doses. Twenty-one held-out positives is a small class. Do not read `source.csv` or `referee/truth.csv` from the submission. Fit every parameter on the training tables.

## Ideas

The baseline is a class-balanced logistic regression on the numeric descriptors, standardized from the training rows only. It ignores the SMILES string. A method can use the structure, a toxicity model, or a smaller set of descriptors. State what was estimated from the training compounds.
