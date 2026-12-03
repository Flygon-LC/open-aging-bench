# `senescence-transfer`: predict a senescent cell's expression change in a cell type and trigger the method has not seen

**Damage class:** death-resistant cells (ApoptoSENS, block `senescent-cells`).
**Virtual human ladder:** rung 1, one cell. Opened 2026-12-03. Backtest: every number scored here is public.

## The question

Senescent cells stop dividing, resist removal and change how they behave and what they secrete. Removing
them, or the damage they cause, is one of the seven SENS repair classes. Any model that is meant to
simulate cells, from Google DeepMind's CellGemma up to a whole virtual human, has to get this transition
right. It also has to get it right for cell types and triggers it was not trained on, because the
senescent program differs with the cell of origin (Casella et al. 2019).

Given seven or fewer senescence models (a cell line pushed into senescence one way, with matched
controls), plus the control cells and description of one more model, predict how each gene's
expression changes when that held-out model becomes senescent.

## Data

[GSE130727](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE130727), Casella G. et al.,
*Transcriptome signature of cellular senescence*, Nucleic Acids Res. 47(14):7294–7305 (2019),
[doi:10.1093/nar/gkz555](https://doi.org/10.1093/nar/gkz555). Bulk RNA-seq read counts, 37 samples, in
eight models:

| Fold | Cells | Trigger | Controls | Senescent |
|---|---|---|---:|---:|
| `haec-ir` | HAEC, aortic endothelial | 4 Gy ionizing radiation | 2 | 3 |
| `huvec-ir` | HUVEC, umbilical vein endothelial | 4 Gy ionizing radiation | 3 | 3 |
| `imr90-ir` | IMR-90, lung fibroblast | 10 Gy ionizing radiation | 2 (shared) | 2 |
| `imr90-rs` | IMR-90, lung fibroblast | replicative exhaustion | 2 (shared) | 2 |
| `wi38-dox` | WI-38, lung fibroblast | doxorubicin, two batches | 2 + 2 | 2 + 2 |
| `wi38-ras` | WI-38, lung fibroblast | oncogenic HRAS G12V (control: empty vector) | 2 | 2 |
| `wi38-ir` | WI-38, lung fibroblast | 10 Gy ionizing radiation | 2 | 2 |
| `wi38-rs` | WI-38, lung fibroblast | replicative exhaustion | 2 | 2 |

`scripts/snapshot_casella.py` builds `data/casella2019/` from the pinned GEO archive. It keeps the
12,409 HGNC protein-coding genes with a mean CPM of at least 1 over the control samples. The filter uses
controls only, so the choice of scored genes does not depend on any senescent sample. The sample table
(which GSM belongs to which model, batch and role) is curated in that script from the GEO titles.

## What the sandbox gives you

`predict(train, target)` is called once per fold (see `bench/sandbox.py` for the full interface):

- `train.X`: log2(CPM + 1) of every training sample. `train.samples` describes each row, and
  `train.models` describes each training model. `train.lfc` holds each training model's fold change,
  the same quantity that is scored.
- `target`: the held-out model's cell line, cell type, tissue and trigger, plus `target.controls`, the
  log2(CPM + 1) of its **control** samples. Its senescent samples are never written to the sandbox.
- `train.genes` and `train.symbols` are the Ensembl ids and HGNC symbols, so methods that use prior
  biology (gene sets, pathways, a pretrained model's gene vocabulary) can map onto them.

The training folds leave out the held-out model and every model that shares a control sample with it.
The two IMR-90 models share their controls, so each IMR-90 fold is trained without any IMR-90 data. The
two IMR-90 folds are the hardest; that is where a model has to generalize to a new cell line.

## Metric

For each fold: the Pearson correlation, across the 12,409 genes, between your prediction and the measured
fold change. The fold change is the mean log2(CPM + 1) of the senescent samples minus that of the matched
controls, per batch, averaged over batches. The score is the mean over the eight folds. Higher is better.
A constant prediction scores 0. A new best must beat the current best by at least 0.005.

The checker also reports a **residual** score, which is not ranked: the same correlation after
subtracting the training models' average fold change from both sides. It measures what a method gets right
beyond the shared senescence program. The mean-shift baseline scores exactly 0 on it.

## Baselines

| Method | Score | Residual |
|---|---:|---:|
| `mean-shift`: average training response (CellGemma's reference baseline) | 0.264 | 0.000 |
| `shared-traits`: weight training models by shared cell line, cell type and trigger | 0.320 | 0.269 |
| `control-similarity`: weight training models by how similar their control cells are | 0.394 | 0.294 |

The live table is [results/LEADERBOARD.md](../../results/LEADERBOARD.md).

## Ideas

- Learn a map from control state to senescent shift that transfers across cell lines, not just a
  weighted average of training responses.
- Use prior biology through `train.symbols`: senescence gene sets such as SenMayo (Saul et al., Nat.
  Commun. 2022), the shared signature in Casella et al. (2019), or the trigger-specific signatures in
  Hernandez-Segura et al. (Curr. Biol. 2017). Gene lists have to be written into the method (the lint
  allows strings up to 300 characters and no file reads); cite where they come from.
- A pretrained cell model such as CellGemma cannot run inside this sandbox: it is too large and has no
  network. A distilled prior, for example a low-rank gene embedding that fits in the 40 KB file limit, can.
  A notes file describing how a full model does on these folds when run outside the sandbox is welcome.

## Pitfalls

- This is a backtest on public data. The fold changes can be computed from GEO. A method that encodes
  them is not a method; a person reviews every merge for that.
- One study, one lab, bulk RNA-seq, two or three replicates per arm. A good score here is evidence about
  these eight models and this metric, not about senescence in tissue or in people.
- Doxorubicin and oncogenic RAS also act on cells beyond inducing senescence. Part of each fold change is
  the trigger, not the senescent state.
- Nothing here is a treatment or medical advice.
