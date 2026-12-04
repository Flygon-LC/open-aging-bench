# `senescence-onset`: predict where a fibroblast is heading 7 and 10 days into DNA-damage-induced senescence

**Damage class:** death-resistant cells (ApoptoSENS, block `senescent-cells`).
**Virtual human ladder:** rung 2, a cell over time. Opened 2026-12-03. Backtest: every number scored here is public.
**Data type:** single-cell RNA-seq, summed per sample (pseudobulk).

## The question

After DNA damage a fibroblast does not become senescent at once. Over days it moves from a damage
response through cell-cycle arrest to the full senescent state, including its secretions. A model of
cells over time has to extrapolate that path. Given the first days of the response (and two other
routes into senescence in the same cells), predict the state at day 7 and at day 10.

## Data

[GSE226225](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE226225), Wechter N. et al.,
*Single-cell transcriptomic analysis uncovers diverse and dynamic senescent cell populations*, Aging
(Albany NY) 15(8):2824–2851 (2023), [doi:10.18632/aging.204666](https://doi.org/10.18632/aging.204666)
(CC BY). 10x single-cell RNA-seq of WI-38 lung fibroblasts.

| Model | What | Control | Cells (treated) | Role |
|---|---|---|---:|---|
| `eto-d01`, `eto-d02`, `eto-d04` | etoposide 50 µM, days 1, 2, 4 | day 0 (DMSO), 6,518 cells | 4,221 / 5,135 / 4,700 | training |
| `eto-d07` | day 7 | day 0 | 4,749 | fold (trains on days 1–4) |
| `eto-d10` | day 10 | day 0 | 3,858 | fold (trains on days 1–7) |
| `rs-pdl57` | replicative senescence, PDL 57, two replicates | proliferating PDL 24, 5,608 cells | 2,920 + 2,670 | training |
| `ir-10gy` | 10 Gy irradiation, two replicates | proliferating PDL 24 | 5,173 + 3,519 | training |

`scripts/snapshot_wechter.py` downloads each count matrix (about 900 MB in all), checks its pinned
sha256, sums every deposited cell into one profile per sample, and keeps 11,917 protein-coding genes.
A fold never trains on its own day or a later one (`trainBeforeDose`). Every time point shares the day-0
control (`allowSharedControls`).

## Interface and metric

`predict(train, target)`, as in `senescence-transfer`. `target.dose` is the held-out day;
`train.models[i]["dose"]` is each training day (None for the replicative and irradiation models).

There is one day-0 sample, so every fold change shares its noise, and the response at days 7 and 10
looks much like the average response (the mean shift alone correlates 0.93). The task is therefore
**ranked on the residual**: the correlation after subtracting the training models' average change from
both sides, which removes both. The mean shift scores 0. The plain correlation is reported as `pearson`.

## Baselines

| Method | Score (residual) | Day 7 | Day 10 |
|---|---:|---:|---:|
| `mean-shift` | 0.000 | 0.000 | 0.000 |
| `latest-day`: copy the latest training day | 0.738 | 0.686 | 0.791 |
| `linear-in-log-time`: each gene linear in log(day) | 0.761 | 0.703 | 0.819 |

## Pitfalls

- One cell line, one time course, one sample per day. Two folds. Treat scores as preliminary.
- The pseudobulk discards what single cells show best: that a population is a mix of states, and that
  the mix shifts over time. A cell-level version (predict the distribution, not the mean) is the next
  step for this dataset.
- Etoposide also kills cells; the cells left at day 10 are a selected population.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
