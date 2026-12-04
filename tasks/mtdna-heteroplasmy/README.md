# `mtdna-heteroplasmy`: predict a cell's expression at a mutant mtDNA fraction the method has not seen

**Damage class:** mitochondrial mutations (MitoSENS, block `mito-mutations`).
**Virtual human ladder:** rung 1, one cell. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

Cells carry hundreds of copies of mitochondrial DNA, and with age some copies carry mutations. What
matters is the fraction (heteroplasmy). MitoSENS proposes to make mtDNA mutations harmless, so a cell
model has to say what a given mutant fraction does to the cell, including at fractions nobody measured.
Picard et al. (2014) found that the nucleus does not respond gradually: as the fraction of the MELAS
mutation m.3243A>G rises, gene expression jumps between a few distinct states.

Given the expression change, against wild-type, of cybrids at the other mutant fractions, plus the rho0
line that has no mtDNA, predict the change at a held-out fraction.

## Data

[GSE56158](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56158), Picard M. et al., *Progressive
increase in mtDNA 3243A>G heteroplasmy causes abrupt transcriptional reprogramming*, PNAS
111(38):E4033–E4042 (2014), [doi:10.1073/pnas.1414028111](https://doi.org/10.1073/pnas.1414028111).

143B osteosarcoma cybrids share one nuclear genome and carry 0, 20, 30, 50, 60, 90 or 100% m.3243A>G
mtDNA. Each fraction is **one cell line**, sequenced in three runs; the runs are not independent
cultures. `scripts/snapshot_picard.py` stores the deposited RPKM per run and keeps the 7,719
protein-coding genes with a mean RPKM of at least 1 in the wild-type runs.

Folds: `het-020`, `het-030`, `het-050`, `het-060`, `het-090`. The 100% line (`het-100`) and the rho0
line (`rho0`, `dose` None) are always in training.

## Interface and metric

`predict(train, target)`, as in `senescence-transfer`. `target.dose` is the held-out percent mutant
mtDNA, and each `train.models[i]["dose"]` is a training line's. The controls of every model are the same
three wild-type runs (`allowSharedControls`), so `target.controls` is the wild-type line.

The task is **ranked on the residual**: the correlation across genes between predicted and measured
change after subtracting the training lines' average change from both. That removes what all mutant
lines share, and also the wild-type runs' noise, which every fold change contains. The mean-shift
baseline scores 0. The plain correlation is reported as `pearson`.

## Baselines

| Method | Score (residual) | Plain correlation | 90% fold |
|---|---:|---:|---:|
| `mean-shift` | 0.000 | 0.618 | 0.000 |
| `nearest-level` | 0.474 | 0.701 | −0.112 |
| `linear-interpolation` | 0.517 | 0.746 | 0.115 |

Interpolation works between 20 and 60%. At 90% it fails: neither the 60% nor the 100% line resembles
the 90% line, which matches the abrupt states the paper describes. Predicting such a jump without having
seen it is the problem.

## Pitfalls

- One cell line per fraction. Differences between lines include clonal differences, not only
  heteroplasmy. Three sequencing runs average out sequencing noise only.
- Osteosarcoma cybrids, not aged tissue. Heteroplasmy in aging is usually lower, varies from cell to
  cell, and involves deletions as well as point mutations.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
