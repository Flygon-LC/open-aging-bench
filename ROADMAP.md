# Roadmap

These tasks are planned, not open. Each needs its data snapshot, licence check, split and brief
before it opens. Discussion goes in issues.

1. **Epigenetic clock transfer.** Train an age predictor on one public DNA-methylation cohort (GEO) and
   score it on another from a different platform or population. Score: median absolute error in years,
   plus the correlation of age acceleration with mortality where the cohort has it. Open questions:
   which GEO series allow redistribution of processed beta values, and whether series matrices of
   several hundred MB are workable in CI (they probably need a feature-selected snapshot).
2. **Replication: Interventions Testing Program.** Reproduce the reported median and maximum lifespan
   effects of published ITP compounds from the raw survival data (Mouse Phenome Database). Score:
   agreement with the published estimates within a stated tolerance. This is the analogue of a "known
   result" on Left to Solve, a check that the record is reproducible.
3. **Old-age mortality (85+).** Forecast death rates above 85, where data are sparse and models
   disagree. This needs a source with single ages above 85. The Human Mortality Database has them, but it
   requires registration to download, so its terms must be checked before a snapshot goes in the repo.
4. **Biomarker mortality prediction (NHANES).** Predict mortality from public NHANES lab values with
   the linked public-use mortality file, scored on a held-out set. The scored labels must stay out of
   the sandbox, and the task must avoid anything that reads as individual risk advice.

Closed 2026-12-01: `eu-mortality-backtest`, `eu-mortality-2025`. They are a side measurement of
population death rates, not the open work.

Open: `senescent-cells` (death-resistant cells). The dataset is the Smer-Barreto training table on
Zenodo, 10.5281/zenodo.7870357, CC BY 4.0. The scored senolytic labels stay out of the sandbox.
The other six damage classes stay planned until each has a dataset that can be redistributed.
