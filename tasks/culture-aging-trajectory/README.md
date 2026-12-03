# `culture-aging-trajectory`: predict where a fibroblast line's gene expression is heading as it ages in culture

**Damage class:** death-resistant cells (ApoptoSENS, block `senescent-cells`), with mitochondrial
disease lines (MitoSENS).
**Virtual human ladder:** rung 2, a cell over time. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

Rung 1 asks how a cell responds to one perturbation. Rung 2 asks where a cell's state is heading. Primary
fibroblasts divide for months and then stop. On the way, their expression drifts toward senescence, and a
mitochondrial defect changes how fast and in which direction. Given the full early-to-late change of
five fibroblast lines, plus the early time points of a sixth, predict that sixth line's change from early
to late culture.

## Data

[GSE179848](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE179848), the Cellular Lifespan Study:
Sturm G. et al., Sci. Data 9:751 (2022), [doi:10.1038/s41597-022-01852-y](https://doi.org/10.1038/s41597-022-01852-y)
(CC BY 4.0); Sturm et al., Commun. Biol. 6:22 (2023). Untreated cultures at 21% oxygen, sampled about
every two weeks.

| Fold | Line | Condition | Biopsy site | Early (days) | Late (days) |
|---|---|---|---|---|---|
| `hc1-aging` | HC1 | healthy | breast | 21, 37, 53 | 181, 202 |
| `hc2-aging` | HC2 | healthy | breast | 22, 38, 53 | 182, 202 |
| `hc3-aging` | HC3 | healthy | foreskin | 22, 39, 55 | 100, 140 |
| `surf11-aging` | SURF1_1 | SURF1 mutations | forearm | 22, 39, 55 | 100, 140 |
| `surf12-aging` | SURF1_2 | SURF1 mutations | forearm | 21, 38, 54 | 116, 136 |
| `surf13-aging` | SURF1_3 | SURF1 mutations | forearm | 22, 38, 53 | 83, 98 |

"Late" is each line's last two samples, when division has nearly stopped. The lines reach that point at
different days. SURF1 deficiency is a nuclear-encoded complex IV assembly defect (Leigh syndrome); its
lines are `cell_type` `"fibroblast-surf1"`. `scripts/snapshot_sturm_aging.py` builds
`data/sturm2022-aging/` from the same pinned file as `mito-stress-response`: 12,916 protein-coding genes.

## Interface and metric

`predict(train, target)`, as in `senescence-transfer`. Early samples have the role `"control"` and late
samples `"late"`. `target.controls` holds the held-out line's three early samples **in time order**.
Training is the other five lines. The score is the mean over the six folds of the Pearson correlation
across genes between the predicted and the measured late-minus-early change. Higher is better. The
unranked residual score is reported too.

## Baselines

| Method | Score | Residual | Healthy folds | SURF1 folds |
|---|---:|---:|---|---|
| `mean-shift`: every other line's average change | 0.564 | 0.000 | 0.69–0.74 | 0.31–0.50 |
| `same-condition`: weight lines with the same condition 3:1 | 0.559 | 0.248 | 0.72–0.78 | 0.22–0.52 |
| `early-extrapolation`: add the held-out line's own early trend | 0.546 | −0.310 | 0.67–0.74 | 0.28–0.50 |

Nothing beats the average yet. Healthy lines age in culture in a similar way; the SURF1 lines do not
follow them or each other. The held-out line's own early trend, taken naively, hurts.

## Pitfalls

- Six lines from one lab; three per condition. Each fold's training set has two lines of its own condition.
- Lines differ in donor age (0–18 years), sex and biopsy site as well as condition.
- Two windows, not the full time course. Predicting every time point is a natural next version.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
