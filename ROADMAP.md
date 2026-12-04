# Roadmap

As of 2026-12-03 the aim is a public, machine-scored set of building blocks covering all seven
SENS damage classes, and the measurements needed to see whether those repairs change aging as a
whole. The seven classes are from de Grey et al., Ann. N.Y. Acad. Sci. 2002
([doi:10.1111/j.1749-6632.2002.tb02115.x](https://doi.org/10.1111/j.1749-6632.2002.tb02115.x)):

1. Cell loss and tissue atrophy
2. Cancer-causing nuclear mutations
3. Mitochondrial mutations
4. Death-resistant cells
5. Intracellular aggregates
6. Extracellular aggregates
7. Extracellular cross-links

None of these tasks is a treatment. Nothing here is medical advice. The work of this bench is
the seven classes above. A block stays planned until its data can be redistributed, its metric
needs no human judgement, and the scored labels stay out of the sandbox. Discussion goes in
issues. Do not open a pull request that adds a task before that issue.

## Open: damage-class tasks

- `senescence-transfer` (opened 2026-12-03): death-resistant cells (ApoptoSENS), ladder rung 1.
  Predict the senescent transcriptome of a cell line and trigger left out of training, from
  GSE130727 (Casella et al. 2019). Baselines: mean shift 0.264, shared traits 0.320, control
  similarity 0.394 (mean Pearson over 8 folds).
- `senescence-cross-study` (opened 2026-12-03): death-resistant cells, rung 1. Train on GSE130727,
  score on five strains from another lab (GSE63577, Marthandan et al. 2016). Baselines: mean shift
  0.470, control similarity 0.465, shared traits 0.390: the within-study winner does not transfer.
- `mito-stress-response` (opened 2026-12-03): mitochondrial mutations (MitoSENS), rung 1. A held-out
  donor's response to chronic oligomycin or mitochondrial nutrient-uptake inhibitors (GSE179848, Sturm
  et al. 2022). Baselines: mean shift 0.390, control similarity 0.392, shared traits 0.483.
- `lysosomal-storage-response` (opened 2026-12-03): intracellular waste (LysoSENS), rung 1. A held-out
  donor's response to sucrose accumulating in its lysosomes (GSE106928, Samarani et al. 2018). Mean
  shift 0.599, same condition 0.725.
- `mtdna-heteroplasmy` (opened 2026-12-03): mitochondrial mutations, rung 1, with real mtDNA
  mutations. Predict a cybrid's expression at a held-out fraction of m.3243A>G (GSE56158, Picard et
  al. 2014). Linear interpolation 0.517, but it fails at 90%, where the cells jump to another state.
- `senescence-onset` (opened 2026-12-03): rung 2, single-cell data summed per sample. Predict days 7 and
  10 of etoposide-induced senescence in WI-38 cells from days 1-4 (GSE226225, Wechter et al. 2023).
  Ranked on the residual: latest day 0.738, linear in log time 0.761.
- `culture-aging-trajectory` (opened 2026-12-03): rung 2, a cell over time. A held-out fibroblast
  line's change from early to late culture, three healthy and three SURF1-mutant lines (GSE179848).
  Mean shift 0.564; nothing beats it yet.
- `reprogramming-response` (opened 2026-12-03): epigenetic rejuvenation, beyond the SENS classes,
  rung 1. A held-out donor's response to maturation phase transient reprogramming (GSE165177, Gill et
  al. 2022), ranked on the residual beyond the average response (mean shift 0, control similarity 0.134).
- `cell-loss-fibers` (opened 2026-12-03): cell loss and tissue atrophy (RepleniSENS).
- `methylation-age` (opened 2026-12-03): damage readout.

## The virtual human ladder

CellGemma (Google DeepMind, 2026) predicts how one cell's genes respond to a drug or an edit. The
ladder extends that toward a model of the whole body, one level at a time. Each rung is a scored task
on data the method never saw, and a method on one rung may call a method from the rung below.

| Rung | Level | Question | SENS classes | Status |
|---|---|---|---|---|
| 1 | One cell | How a cell's expression changes under damage and repair: senescence, mitochondrial stress, lysosomal overload, partial reprogramming, in cell types not seen in training | ApoptoSENS, MitoSENS, LysoSENS | Open: `senescence-transfer`, `senescence-cross-study`, `mito-stress-response`, `mtdna-heteroplasmy`, `lysosomal-storage-response`, `reprogramming-response` |
| 2 | A cell over time | The path into senescence, or back out under partial reprogramming, scored on held-out time points | ApoptoSENS, epigenetic | Open: `culture-aging-trajectory`, `senescence-onset` |
| 3 | Cells together | What damaged cells do to their neighbours: senescence secretions, aged tissue neighbourhoods (conditioned-medium and spatial data) | ApoptoSENS | Planned |
| 4 | Tissue | Cell loss, composition and matrix stiffening in aged tissue, predicted from cell-level models | RepleniSENS, GlycoSENS, AmyloSENS | Planned |
| 5 | Organism | A published intervention's effect on mouse health and lifespan, scored against results reproduced from the raw data | all | Planned |
| 6 | Human | Damage readouts and function in held-out human cohorts | all | Planned |

Next for rung 1: real lysosomal waste (lipofuscin, A2E) in place of sucrose. Next for rung 2: a
cell-level version of `senescence-onset` that scores the predicted distribution of cell states, not
the mean, and the full time courses of the Cellular Lifespan Study instead of two windows. Rung 2
can start from the same Cellular Lifespan Study: its time courses are already pinned in
`data/sturm2022/` for days 21-115.

## Side measurement: population death rates

How fast death rates change with age. This is one population-level trace of aging as a whole.
It is not a repair of any of the seven classes, and another forecast here is not progress on
them. Leave these tasks as they are.

- `eu-mortality-backtest` (opened 2026-11-28)
- `eu-mortality-2025` (opened 2026-11-28, prospective)

`cell-loss-fibers` is open. These two stay as they are.

### Molecular pilots

[Run the four protocols](molecular/README.md). Two public GEO studies supply the methylation train/test cohorts and one supplies a fibroblast stage-transfer pilot and a held-out combination pilot. The fibroblast pilots still need redistribution clearance and hidden outcomes.

## Planned: other measurements

Each needs its data snapshot, licence check, split and brief before it opens.

- **Damage readouts.** `methylation-age` is open (2026-12-03): predict chronological age on the
  held-out cohort, scored by median absolute error in years. The [same-platform pilot](molecular/README.md#chronological-age-across-cohorts)
  is that split. A readout of damage, not a repair. A later readout can add the correlation of age
  acceleration with mortality where a cohort publishes it.
- **Reproduce published lifespan results.** Reproduce the reported median and maximum lifespan
  effects of published Interventions Testing Program compounds from the raw survival data (Mouse
  Phenome Database). Score: agreement with the published estimates within a stated tolerance.
  This checks the record before anyone builds on it.
- **Biomarker mortality (NHANES).** Predict mortality from public NHANES lab values with the linked
  public-use mortality file, scored on a held-out set. The scored labels must stay out of the
  sandbox, and the task must not read as advice about a person.
- **Old-age mortality (85+).** Forecast death rates above 85, still inside the population-death-rate
  block. This needs single ages above 85. The Human Mortality Database has them, but it requires
  registration, so its terms must be checked before a snapshot goes in the repo.

## Planned: one task for each damage class

A future task scores a research question about that class. It does not recommend what a person
should take.

| Block | Damage |
|---|---|
| `cell-loss` | Cell loss and tissue atrophy. Open task: `cell-loss-fibers` |
| `nuclear-mutations` | Cancer-causing nuclear mutations |
| `mito-mutations` | Mitochondrial mutations |
| `senescent-cells` | Death-resistant cells. Open tasks: `senescence-transfer`, `senescent-cells-screen` |
| `intracellular-aggregates` | Junk inside cells |
| `extracellular-aggregates` | Junk outside cells |
| `crosslinks` | Stiffening cross-links |
