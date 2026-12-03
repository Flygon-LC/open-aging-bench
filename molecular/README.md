# Molecular benchmark pilots

As of December 3, 2026. Three retrospective splits have local baseline results. The prospective protocol awaits a study with outcomes still under embargo. The pilots accept numeric predictions from any model. They run outside the public mortality submission ledger.

## Reproduce the pilots

Run from the repository root with the pinned Python environment from `tools/oab.sh setup`. The transfer preparation additionally uses pyBigWig 0.3.30. Raw measurements are fetched from GEO and UCSC on demand. Keep referee files and raw downloads outside an entrant’s working directory. Only offer the public input directory to entrants. Use data-only CSV submissions.

```sh
work=$(mktemp -d)
python3 molecular/fetch.py age "$work/raw"
.venv/bin/python molecular/prepare_age.py "$work/raw" "$work/methylation-age"
.venv/bin/pip install pyBigWig==0.3.30
python3 molecular/fetch.py transfer "$work/raw"
.venv/bin/python molecular/prepare_transfer.py "$work/raw" "$work"

for track in aging-transfer split-comparison methylation-age; do
  for method in average linear; do
    pred="$work/$track/$method.csv"
    tools/oab.sh molecular "$track" "$work/$track/public" baseline "$method" "$pred"
    tools/oab.sh molecular "$track" "$work/$track/public" score "$pred" "$work/$track/referee/truth.csv" --method "$method"
  done
done
```

The source manifest pins the exact download bytes. The two blood matrices total about 90 MB compressed. The fibroblast coverage files total about 1.2 GB. These commands rebuild the splits and scores locally. The public task `methylation-age` is the committed 32-probe snapshot of the age split. The fibroblast coverage files are not a public submission round.

| Pilot | Evaluation set | Constant baseline | Ridge regression |
|---|---|---:|---:|
| Later-passage response | 3 treatment conditions | 0.384 | 0.447 |
| Unseen combination | 3 cell stages | 0.657 | 0.770 |
| Cross-cohort age | 93 samples | 26.15 years | 5.48 years |

[Machine-readable pilot results](pilot-results.json) include per-condition scores and the prediction commitments.

The response metric is the equally weighted mean of within-condition Pearson correlations across genes between predicted and observed changes from matched controls. A constant prediction receives zero. A constant reference invalidates the panel. Higher is better. Age uses median absolute error in years, lower is better. The constant baseline predicts the training mean delta vector or the training median age. Ridge uses training-only feature standardization and a fixed penalty of one.

### Aging-cell transfer

[GSE146575](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE146575) sampled one BJ fibroblast line across three passage stages under continuous exposures. Use matched vehicle controls at each passage. Fit six early/intermediate responses and predict the three late responses (GSM4395613–15). Drug exposure during passaging can change the resulting cell state. This assay measures a passage-dependent expression contrast and has one sample per condition.

For a compact, outcome-independent panel, take 256 autosomal RefSeq coding gene names in SHA-256 order from the pinned hg18 annotation. Use the longest transcript span per gene. Sum the absolute integrated coverage from both strand tracks per gene body, divide by span, then take log1p and subtract the matched log control. This pilot measures changes in published coverage tracks. CellGemma’s original tests use a different expression pipeline.

### Baseline comparisons and release splits

[Published split inventory](published-splits.csv) records the 32 author-reported rows from the [pinned CellGemma card](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md). The [report](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf) describes cross-screen quarantine and additional comparisons. Exact sample membership for the full suite remains outstanding. [Public manifest request](https://huggingface.co/google/cellgemma-e4b/discussions/1).

The [transfer membership](aging-transfer-split.csv) and [combination membership](split-comparison-split.csv) give the exact GEO sample IDs. The runnable Flygon split holds out the combined exposure at all three stages (GSM4395607, GSM4395611 and GSM4395615). Fit on the six single exposures. Each method gets identical training rows, test controls and a fixed gene panel. For an official replay, replace the pilot inputs with public matrices prepared using the authors’ preprocessing, decoder revision, gene universe, split IDs and cross-screen exclusions. Supply continuous control-subtracted predictions in the same units as the referee. An independent replay needs a separate run per setting. Apply the authoritative condition IDs after harmonization with:

```sh
.venv/bin/python molecular/prepare_split.py features.csv control-subtracted.csv membership.csv "$work/replay"
```

The membership CSV contains exactly `id,split` with one `train` or `test` assignment per condition. The importer aligns rows and writes the public inputs and referee outcomes separately.

### Chronological age across cohorts

Train on 365 included whole-blood controls from [GSE41037](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE41037). Evaluate on all 93 women in [GSE20236](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE20236). Both use the Illumina 27K array. Retain 32 shared probes with highest absolute training age correlation and fill missing beta values with training medians. Differences in age distribution contribute to the constant baseline’s error. The endpoint measures chronological age. Neither mortality nor repair is scored.

An AlphaGenome 2 reference entry must supply final age predictions with the same held-out sample IDs. Record the model revision, cell condition, genome assembly, probe mapping and the fixed method converting methylation into age. A fixed sequence and cell condition return the same reference across individuals, so the method needs a sample-specific measurement. Declare access terms and any overlap with evaluation data. The ridge score above uses measured beta values alone. To evaluate sample-conditioned model estimates, map the output to beta fractions on the frozen 32-probe panel. The adapter fits the clock solely on measured training values, then applies that same clock to the supplied estimates. Keep model outputs local under the applicable access terms.

```sh
tools/oab.sh molecular methylation-age "$public" reference-age "$work/predicted-betas.csv" "$work/ages.csv"
tools/oab.sh molecular methylation-age "$public" score "$work/ages.csv" "$truth" --method "$model_revision"
```

### Prospective perturbation round

Before outcomes are accessible, register the study, model training cutoff, assay, ordered genes, matched controls, preprocessing, planned release and closing time. Confirm the evaluated measurements were unavailable to the model and entrants. Release public inputs and a `round.json` with string fields `study`, `model_cutoff`, `outcome_source`, `preprocessing` and `closes` (ISO timestamp with UTC offset). Three numeric CSVs define the public split. Each has a unique first column named `id`. Training predictors and test predictors share columns. Training outcomes name the genes. Predictions must match every test ID and outcome column.

```sh
tools/oab.sh molecular prospective "$public" freeze "$predictions" --method "$model_revision"
# Once outcomes are released, the referee reads the digest from the dated registry.
tools/oab.sh molecular prospective "$public" score "$predictions" "$truth" --method "$model_revision" --digest "$published_digest"
```

Archive the prediction file and put the printed digest in an independently timestamped record before closing. The digest binds the model identifier, predictions, public matrices and round manifest. A digest produced after unblinding provides no evidence of timing. The referee verifies the timestamp, actual release time and source of the measured deltas before accepting a result. Retain scores for every registered method, including failures. No prospective result exists yet.
