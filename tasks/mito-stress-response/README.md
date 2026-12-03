# `mito-stress-response`: predict how a new donor's fibroblasts respond to chronic mitochondrial stress

**Damage class:** mitochondrial mutations (MitoSENS, block `mito-mutations`).
**Virtual human ladder:** rung 1, one cell. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

Mitochondrial DNA mutations that accumulate with age leave cells with defective oxidative phosphorylation
(OXPHOS). MitoSENS proposes to make that damage harmless. To judge any such repair, a cell model first
has to predict what an OXPHOS defect does to a cell. This task uses two chemical stresses as a
controlled stand-in for that defect, in primary human fibroblasts grown for months:

- **oligomycin** (1 nM, every passage): inhibits ATP synthase, complex V;
- **mitoNUITs**, mitochondrial nutrient uptake inhibitors: UK5099 (mitochondrial pyruvate carrier),
  etomoxir (CPT-1, fatty acids) and BPTES (glutaminase), which starve the TCA cycle and inhibit OXPHOS
  upstream of the respiratory chain.

Given two donors' responses to both stresses, plus the untreated cells and description of a third donor,
predict how each gene's expression changes when that donor's cells are put under one of the stresses.

## Data

[GSE179848](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE179848), the Cellular Lifespan Study:
Sturm G. et al., *A multi-omics longitudinal aging dataset in primary human fibroblasts with mitochondrial
perturbations*, Sci. Data 9:751 (2022), [doi:10.1038/s41597-022-01852-y](https://doi.org/10.1038/s41597-022-01852-y)
(CC BY 4.0). Results in Sturm et al., Commun. Biol. 6:22 (2023),
[doi:10.1038/s42003-022-04303-x](https://doi.org/10.1038/s42003-022-04303-x).

Each treated sample is paired with the untreated sample of the same donor grown the same number of days
(every pair matches to the day), from day 21 to day 115. Later samples are left out so the response
measured is to the stress, not to the end of the cells' replicative lifespan.

| Fold | Donor (biopsy site) | Stress | Day-matched pairs |
|---|---|---|---:|
| `hc1-oligomycin` | HC1 (breast) | oligomycin | 6 |
| `hc1-mitonuits` | HC1 | mitoNUITs | 6 |
| `hc2-oligomycin` | HC2 (breast) | oligomycin | 6 |
| `hc2-mitonuits` | HC2 | mitoNUITs | 7 |
| `hc3-oligomycin` | HC3 (foreskin) | oligomycin | 3 |
| `hc3-mitonuits` | HC3 | mitoNUITs | 4 |

`scripts/snapshot_sturm.py` builds `data/sturm2022/` from the authors' pinned gene-level counts
(tximport, length-scaled). It keeps the 12,861 HGNC protein-coding genes with a mean CPM of at least 1
over the control samples used.

## Interface and metric

`predict(train, target)`, as in `senescence-transfer`. The perturbed arm's role is `"treated"`, and
`target.inducer` is `"oligomycin"` or `"mitonuits"`. The two stresses of one donor share their control
samples, so each fold leaves that donor out entirely: training is always the other two donors. Each
model's fold change is treated minus control, per day, averaged over days. The score is the mean over the
six folds of the Pearson correlation across genes. Higher is better. The unranked residual score is
reported too.

## Baselines

| Method | Score | Residual |
|---|---:|---:|
| `mean-shift`: average response of the other donors to both stresses | 0.390 | 0.000 |
| `shared-traits`: the other donors' response to the same stress, shrunk toward the other stress | 0.483 | 0.514 |
| `control-similarity`: weight by how similar the untreated cells are, ignoring the stress | 0.392 | 0.030 |

With `shared-traits`, the oligomycin folds score 0.56–0.85 and the mitoNUITs folds 0.16–0.44: the
mitoNUITs response is either weak and noisy at these doses, or it depends on the donor. A method that explains the
mitoNUITs folds would be a finding.

## Pitfalls

- A chemical OXPHOS defect is not an mtDNA mutation. Mutant mitochondria are mosaic within a cell and
  between cells; a drug acts on all of them. This task is the step before mutation-specific ones.
- Three donors, one lab. Each fold's training set is only two donors.
- The fold change is averaged over days 21–115, and the response changes over that time. The time
  course itself is ladder rung 2, a cell over time.
- Backtest on public data; a person reviews every merge. Nothing here is a treatment or medical advice.
