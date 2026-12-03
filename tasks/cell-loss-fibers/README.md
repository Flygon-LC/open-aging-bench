# cell-loss-fibers

Predict the myofiber-type composition of held-out human muscle donors. This is a readout of cell loss and tissue atrophy, the first of the seven SENS damage classes. It is not a treatment, and it is not medical advice.

## Data

Supplementary myofiber table from the human skeletal muscle aging atlas, Nature Aging, 15 April 2024 ([doi:10.1038/s43587-024-00613-3](https://doi.org/10.1038/s43587-024-00613-3)). The article is CC BY 4.0, and this snapshot is the "Myofiber count_IF" sheet of `43587_2024_613_MOESM7_ESM.xlsx` (sha256 `20eb575736aa66b5578289526b0cbedec4d38b9708f5d4001fedc65c7d6e4016`, retrieved 2026-12-03). The workbook is `data/cell-loss-fibers/source.xlsx`. Rebuild the tables with `python3 tools/prepare_fibers.py`.

Eleven donors. Each row is that donor's percentage of four immunofluorescence classes: MYH1+, MYH2+MYH1+, MYH2+, and MYH7+. The public columns are `MYH1`, `MYH2_MYH1`, `MYH2`, and `MYH7`. Features on every donor are `age_years` and `age_group`.

## Split

A donor is held out when `int(sha256(donor id).hexdigest(), 16) % 4 == 0`. That rule selects M1, M2, M8, and M11. The other seven donors are the training rows. Training labels are in `data/cell-loss-fibers/public/train-y.csv`. Held-out percentages are only in `data/cell-loss-fibers/referee/truth.csv`, which the sandbox does not mount.

## Interface

`forecast(train_x, train_y, test_x)` receives three pandas DataFrames indexed by donor id. `train_y` has the four percentage columns. Return a DataFrame with `test_x`'s index and those columns, or an array of shape `(n_test, 4)` in that column order. Values must be finite. The score is the mean absolute error in percentage points over the 4 donors and 4 types (16 cells). Lower is better. A record must beat the best score by at least 1% relative.

## Pitfalls

Eleven donors is a small table. Four of them are held out, two young and two aged. The labels are composition shares from the published sheet, not a count of fibers that were replaced and not a clinical measurement of a person. Do not read `source.xlsx` or `referee/truth.csv` from the submission. Fit every parameter on `train_x` and `train_y`.

## Ideas

The baseline predicts each type's training median and ignores age. A method can use `age_years`, keep the four shares on a simplex, or borrow strength across types. State what was estimated from the seven training donors.
