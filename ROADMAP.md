# Roadmap

As of 2026-11-28 the aim is a public, machine-scored set of building blocks covering all seven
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

## Side measurement: population death rates

How fast death rates change with age. This is one population-level trace of aging as a whole.
It is not a repair of any of the seven classes, and another forecast here is not progress on
them. Leave these tasks as they are until a damage-class task is open.

- `eu-mortality-backtest` (opened 2026-11-28)
- `eu-mortality-2025` (opened 2026-11-28, prospective)

### Molecular pilots

[Run the four protocols](molecular/README.md). Two public GEO studies supply the methylation train/test cohorts and one supplies a fibroblast stage-transfer pilot and a held-out combination pilot. Public scoring rounds still need redistribution clearance and hidden outcomes.

## Planned: other measurements

Each needs its data snapshot, licence check, split and brief before it opens.

- **Damage readouts.** The [same-platform pilot](molecular/README.md#chronological-age-across-cohorts) has a baseline result. Train an age predictor on one public DNA-methylation cohort (GEO) and score
  it on another from a different platform or population. Score: median absolute error in years,
  plus the correlation of age acceleration with mortality where the cohort has it. A readout of
  damage, not a repair. Open questions: which GEO series allow redistribution of processed beta
  values, and whether series matrices of several hundred MB are workable in CI.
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
| `cell-loss` | Cell loss and tissue atrophy |
| `nuclear-mutations` | Cancer-causing nuclear mutations |
| `mito-mutations` | Mitochondrial mutations |
| `senescent-cells` | Death-resistant cells |
| `intracellular-aggregates` | Junk inside cells |
| `extracellular-aggregates` | Junk outside cells |
| `crosslinks` | Stiffening cross-links |
