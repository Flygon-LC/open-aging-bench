# `reprogramming-response`: predict how transient reprogramming changes a new donor's fibroblasts

**Area:** epigenetic rejuvenation, beyond the seven SENS classes (block `epigenetic`; see
[QUESTIONS.md](../../QUESTIONS.md), "Is loss of epigenetic information a cause of aging").
**Virtual human ladder:** rung 1, one cell. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

Partial reprogramming turns on the Yamanaka factors (OCT4, SOX2, KLF4, c-MYC) briefly and then turns
them off. The cells keep their identity while their gene expression and DNA methylation look younger.
Gill et al. (2022) did this in dermal fibroblasts from three middle-aged donors and report a transcriptome
rejuvenated by about 30 years. A cell model that is meant to design rejuvenation has to predict this
response, and in particular how it differs between people.

Given two donors' responses, plus the negative-control fibroblasts of a third donor, predict how each
gene's expression in the third donor's fibroblasts changes after transient reprogramming.

## Data

[GSE165177](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165177), Gill D. et al., *Multi-omic
rejuvenation of human cells by maturation phase transient reprogramming*, eLife 11:e71624 (2022),
[doi:10.7554/eLife.71624](https://doi.org/10.7554/eLife.71624) (CC BY).

Each **transiently reprogrammed** sample had OSKM on for 10, 13, 15 or 17 days, was sorted for the cells
that had started to reprogram (SSEA4+ CD13−), and was then grown for 4–5 weeks without OSKM. Its
**negative control** is mock-infected fibroblasts of the same donor, sorted and cultured for the same
time, in the same experiment.

| Fold | Donor | Age | Pairs (experiment · days of OSKM) |
|---|---|---:|---|
| `o1-mptr` | O1 | 53 | exp1·17, exp2·10 |
| `o2-mptr` | O2 | 53 | exp1·13, exp1·17, exp2·10, exp2·13 |
| `o3-mptr` | O3 | 38 | exp1·13, exp1·15, exp1·17, exp2·10, exp2·13, exp2·15, exp2·17 |

The authors deposited log2 RPM per gene, not counts. `scripts/snapshot_gill.py` converts back to RPM and
keeps the 12,014 HGNC protein-coding genes with a mean RPM of at least 1 over the paired controls.

## Interface and metric

`predict(train, target)`, as in `senescence-transfer`. The reprogrammed arm's role is `"treated"`, and
`target.inducer` is `"transient-oskm"`. Training is always the other two donors.

The response is very similar between donors. The other two donors' average already correlates 0.81 with
a held-out donor's response, so this task is **ranked on the residual**: the correlation after subtracting
the training donors' average response from both the prediction and the measurement. The mean-shift
baseline scores exactly 0. The plain correlation is reported as `pearson`.

## Baselines

| Method | Score (residual) | Plain correlation |
|---|---:|---:|
| `mean-shift` | 0.000 | 0.811 |
| `control-similarity` | 0.134 | 0.820 |

## Pitfalls

- Three donors, one lab. Each fold's training set is two donors. Treat any score as preliminary.
- Reprogramming length (10–17 days) is averaged within a donor. Predicting the dependence on length is
  ladder rung 2, a cell over time.
- "Younger" here means expression; this task scores the change, not a rejuvenation clock. Whether the
  change improves function is not measured.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
