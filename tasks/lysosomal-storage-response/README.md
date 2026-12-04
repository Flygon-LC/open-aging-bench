# `lysosomal-storage-response`: predict how a new donor's fibroblasts respond to indigestible lysosomal material

**Damage class:** intracellular waste (LysoSENS, block `intracellular-aggregates`).
**Virtual human ladder:** rung 1, one cell. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

With age, material the cell cannot break down (lipofuscin, oxidized cholesterol, A2E in the eye)
accumulates in lysosomes. LysoSENS proposes adding enzymes that can digest it. To judge such a repair, a
cell model first has to predict what the accumulation does to a cell. Human cells have no enzyme for
sucrose: fed to fibroblasts, it is taken up into lysosomes and stays there, swelling them into
"sucrosomes", and the loaded cells stop dividing. It is a clean, reversible stand-in for indigestible
lysosomal storage.

Given other donors' responses, plus the untreated fibroblasts of a held-out donor, predict how each
gene's expression changes after 14 days of sucrose loading.

## Data

[GSE106928](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE106928), Samarani M. et al., *A
lysosome–plasma membrane–sphingolipid axis linking lysosomal storage to cell growth arrest*, FASEB J.
32(10):5685–5702 (2018), [doi:10.1096/fj.201701512RR](https://doi.org/10.1096/fj.201701512RR). Skin
fibroblasts from three healthy people, 88 mM sucrose.

| Model | Donor | Treatment | Untreated / treated | Role |
|---|---|---|---|---|
| `f1-sucrose-14d` | F1 | sucrose, 14 days | 2 / 2 | fold |
| `l37-sucrose-14d` | L37 | sucrose, 14 days | 2 / 2 | fold |
| `l40-sucrose-14d` | L40 | sucrose, 14 days | 3 / 3 | fold |
| `l40-sucrose-2d` | L40 | sucrose, 2 days | 3 / 3 | training only |
| `l40-sucrose-inhibitors-14d` | L40 | sucrose plus β-glucosidase inhibitors (GEO: "sucrose+AMP+DNM"), 14 days | 3 / 3 | training only |

Every fold leaves out all models of its donor (`holdOutSame: ["cell_line"]`), so the L40 fold trains
on F1 and L37 only. The authors deposited CPM tables. `scripts/snapshot_samarani.py` maps the 2017 gene
symbols to Ensembl ids through HGNC and keeps 11,725 protein-coding genes with a mean CPM of at least 1
over the untreated samples. `dose` is the number of days of loading.

## Interface and metric

`predict(train, target)`, as in `senescence-transfer`. `target.inducer` is `"sucrose"` and `target.dose`
is `14`. The score is the mean over the three donors of the Pearson correlation across genes between
the predicted and the measured fold change. Higher is better. The unranked residual score is reported too.

## Baselines

| Method | Score | Residual |
|---|---:|---:|
| `mean-shift`: average of every training model | 0.599 | 0.000 |
| `same-condition`: other donors' response to the same 14-day load | 0.725 | 0.410 |

## Pitfalls

- Sucrose is a model of storage, not lipofuscin. It is inert and reversible; real lysosomal waste is
  oxidized, cross-linked and often toxic in its own right.
- Three donors from one lab, two or three replicates each.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
