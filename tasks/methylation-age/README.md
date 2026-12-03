# methylation-age

Predict chronological age for a held-out blood methylation cohort. This is a damage readout, not one of the seven repair classes, and it is not medical advice. Nothing here says what a person should do about a methylation measurement.

## Data

The public tables are the 32-probe snapshot built by `molecular/prepare_age.py` from two NCBI GEO series matrices. NCBI places no restrictions on the use or distribution of GEO data and does not accept submitter restrictions on reuse ([NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/)).

- Train: 365 included whole-blood controls from [GSE41037](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE41037), "Aging effects on DNA methylation modules in blood tissue" (PMID [23034122](https://pubmed.ncbi.nlm.nih.gov/23034122/)). Series-matrix sha256 `672d31ef4220eac692c358ff1bbdc77c0f895ec3ffd788845261489ec0e5f9ce`.
- Test: all 93 women in [GSE20236](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE20236), "Human Aging-associated DNA Hypermethylation Occurs Preferentially at Bivalent Chromatin Domains" (PMID [20219945](https://pubmed.ncbi.nlm.nih.gov/20219945/)). Series-matrix sha256 `ab083bda21d9a57ee413fd62d2ec91075c065585aca7135bac39090b605f12c2`.

Both series use the Illumina 27k array. The 32 probes are the shared probes with the largest absolute correlation to age in the training cohort only. Missing beta values are filled with that probe's training median. Retrieved 2026-12-03. The series matrices themselves are not stored in the repo; the derived tables are.

## Split

Every training sample's age is in `data/methylation-age/public/train-y.csv`. Every test sample's beta values are in `data/methylation-age/public/test-x.csv`. Test ages are only in `data/methylation-age/referee/truth.csv`, which the sandbox does not mount.

## Interface

`forecast(train_x, train_y, test_x)` receives three pandas DataFrames indexed by GEO sample id. `train_x` and `test_x` have the 32 probe columns. `train_y` has `age_years`. Return a DataFrame with `test_x`'s index and an `age_years` column, or an array of shape `(93, 1)`. Values must be finite. The score is the median absolute error in years on the 93 test samples. Lower is better. A record must beat the best score by at least 1% relative.

## Pitfalls

The two cohorts are not the same population, and their age ranges differ, so a constant age already has a large error. The endpoint is chronological age, not a repair and not a mortality label. Do not type in published ages for the test ids. Fit every parameter on the training tables.

## Ideas

The baseline predicts the training median age for every test sample. A linear model on the 32 betas is the obvious next method. The local pilot's ridge fit, with training-only standardization and a penalty of one, is described in `molecular/README.md`.
