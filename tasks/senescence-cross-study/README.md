# `senescence-cross-study`: predict replicative senescence in another lab's fibroblasts

**Damage class:** death-resistant cells (ApoptoSENS, block `senescent-cells`).
**Virtual human ladder:** rung 1, one cell. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

A model of cells is only useful if it works on data from a lab it has never seen. Different labs grow,
sequence and process cells differently, so a method can look good inside one study by learning that
study's quirks. This task trains only on [`senescence-transfer`](../senescence-transfer/README.md)'s
study and scores on a second, independent one.

Given all eight senescence models of GSE130727 (Casella et al. 2019; NIA, Baltimore), plus the young
(proliferating) cells and description of one strain from GSE63577 (Marthandan et al. 2016; Jena), predict
how each gene's expression changes when that strain reaches replicative senescence.

## Data

- Training: [GSE130727](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE130727), the same snapshot
  as `senescence-transfer` (`data/casella2019/`).
- Scored: [GSE63577](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63577), Marthandan S. et al.,
  *Conserved senescence associated genes and pathways in primary human fibroblasts detected by RNA-seq*,
  PLoS One 11(5):e0154531 (2016), [doi:10.1371/journal.pone.0154531](https://doi.org/10.1371/journal.pone.0154531).
  `scripts/snapshot_marthandan.py` builds `data/marthandan2016/` from the pinned supplementary count table.

| Fold | Strain | Tissue | Young | Senescent | In the training study? |
|---|---|---|---|---|---|
| `jena-bj-rs` | BJ | foreskin | PD 34 ×3 | PD 72 ×3 | no |
| `jena-hff-rs` | HFF | foreskin | PD 16 ×3 | PD 74 ×3 | no |
| `jena-mrc5-rs` | MRC-5 | lung | PD 32 ×3 | PD 72 ×3 | no |
| `jena-imr90-rs` | IMR-90 | lung | PD 31 ×3 | PD 57 ×3 | yes, other lab |
| `jena-wi38-rs` | WI-38 | lung | PD 35 ×3 | PD 57 ×3 | yes, other lab |

Scored genes are those kept in both snapshots: 11,686 protein-coding genes, each expressed in the
control cells of both studies.

## Interface and metric

The same as `senescence-transfer`: `predict(train, target)` is called once per fold. `train` holds the
GSE130727 samples only. `target.controls` holds the young samples of the held-out strain, and
`target.study` names the second study. The score is the mean over the five strains of the Pearson
correlation, across genes, between the predicted and the measured fold change (senescent minus young,
log2(CPM + 1)). Higher is better. The unranked residual score is reported too.

## Baselines

| Method | Score | Residual | Score on `senescence-transfer` |
|---|---:|---:|---:|
| `mean-shift` | 0.470 | 0.000 | 0.264 |
| `shared-traits` | 0.390 | −0.232 | 0.320 |
| `control-similarity` | 0.465 | 0.219 | 0.394 |

Matching on cell line and trigger helps inside one study and hurts across studies. Weighting by control
similarity no longer beats the plain average. A method that does well on both tasks has learned
something about senescence rather than about one lab.

## Pitfalls

- Two labs, but both bulk RNA-seq of cultured fibroblasts. Endothelial models are in training only.
- Replicative senescence only on the scored side. "Young" and "senescent" are the authors' population
  doublings, and how complete the arrest is differs between strains.
- The libraries differ in depth and protocol (50 bp single-end in Jena). Per-gene offsets between the
  studies are part of what a method has to handle.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
