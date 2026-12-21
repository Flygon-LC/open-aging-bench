# Open questions in aging

Generated from [`questions/questions.json`](questions/questions.json) by `tools/build_questions.py`, as of 2026-12-21.

The open questions between today and a human death rate that no longer rises with age. Curated, not exhaustive: the counts are counts of this list. Every status carries a date and at least one source that was opened and supports it. Change a status, its statusAsOf and its sources together, in one pull request, and say why in the pull request. Research, not medical advice: no question here is about what a person should take or do.

**43 of 44 questions are outstanding**: 20 open, 23 partly answered, 1 answered.

## The goal: negligible senescence

A death rate that no longer rises with age. Today an adult's yearly chance of dying roughly doubles every eight years. That doubling, the slope of the Gompertz curve, is what aging looks like in a population. Naked mole-rats show that a mammal can live without it: their death rate does not rise with age. Biological immortality in this sense would not mean never dying. It would mean the risk at 90 is the same as the risk at 30. Sources: [Ruby, Smith and Buffenstein, eLife 2018](https://doi.org/10.7554/eLife.31157); [Jones et al., Nature 2014](https://doi.org/10.1038/nature12789).

## The ladder

Each question feeds one step. A step is reached when its test is met. None has been reached yet.

| Step | Test | Outstanding | Partly answered | Answered |
|---|---|---|---|---|
| 1. Measure aging and its damage | A measure for each damage class and for aging as a whole that changes within months when the damage is repaired, and that predicts outcomes in a trial. Without it, every later step takes a lifetime to test. | 10 | 6 | 0 |
| 2. Repair each damage class in mice | Each of the seven damage classes has a repair that lowers that damage and improves health or lifespan in ordinary old mice, not only in mice engineered to age early. | 14 | 9 | 1 |
| 3. Robust mouse rejuvenation | The LEV Foundation's definition: a treatment, almost certainly a combination, started at 18 months or later in a strain whose mean lifespan is at least 30 months, that raises both mean and maximum lifespan by at least 12 months. | 2 | 0 | 0 |
| 4. Repair damage in people | Each damage class has a repair that lowers the damage in people in a randomized trial and gives a clinical benefit. | 10 | 7 | 0 |
| 5. Rejuvenate older people | A treatment started in older adults lowers their death rate in a randomized trial, or moves a measure that has been validated to predict it. | 4 | 1 | 0 |
| 6. Longevity escape velocity | Repairs improve faster than damage builds up, so remaining life expectancy at older ages rises by more than one year per year. | 3 | 0 | 0 |

## By area

The seven SENS damage classes ([de Grey et al. 2002](https://doi.org/10.1111/j.1749-6632.2002.tb02115.x)), then four areas they do not cover. Hallmarks are from [López-Otín et al. 2023](https://doi.org/10.1016/j.cell.2022.11.001).

| Area | SENS | Hallmarks | Outstanding | Answered |
|---|---|---|---|---|
| [Cell loss and tissue atrophy](#cell-loss) | RepleniSENS | Stem cell exhaustion | 3 | 0 |
| [Cancer-causing nuclear mutations](#nuclear-mutations) | OncoSENS | Genomic instability, Telomere attrition | 3 | 0 |
| [Mitochondrial mutations](#mito-mutations) | MitoSENS | Mitochondrial dysfunction | 3 | 0 |
| [Death-resistant cells](#senescent-cells) | ApoptoSENS | Cellular senescence | 3 | 1 |
| [Junk inside cells](#intracellular-aggregates) | LysoSENS | Loss of proteostasis, Disabled macroautophagy | 3 | 0 |
| [Junk outside cells](#extracellular-aggregates) | AmyloSENS | Loss of proteostasis | 3 | 0 |
| [Stiffening cross-links](#crosslinks) | GlycoSENS | – | 3 | 0 |
| [Lost epigenetic information](#epigenetic) | – | Epigenetic alterations | 3 | 0 |
| [Signals and inflammation](#signals) | – | Altered intercellular communication, Chronic inflammation, Dysbiosis | 3 | 0 |
| [Measurement](#measurement) | – | – | 6 | 0 |
| [Combination and translation](#integration) | – | Deregulated nutrient sensing | 10 | 0 |

Outstanding questions by the work they need: scored task on this bench 1, public data and computation 15, lab work 15, clinical trial 12.

<a id="cell-loss"></a>

## Cell loss and tissue atrophy (RepleniSENS)

Cells that die and are not replaced: neurons, muscle, the thymus, the heart.

### `thymus-regrowth`: Can the shrunken adult thymus be regrown so that it makes new naive T cells again?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** The thymus shrinks from early adulthood, and the supply of new T cells falls with it. Restoring it would repair one organ that the whole immune system depends on.
- **Where it stands:** A small uncontrolled trial (9 men, TRIIM) reported thymus regrowth on imaging. It had no control group.
- **What would settle it:** A randomized trial in older adults that shows thymus regrowth and more new naive T cells, lasting after treatment stops.
- **Sources:** [Fahy et al., Aging Cell 2019](https://doi.org/10.1111/acel.13028)

### `neuron-replacement`: Can transplanted cells replace neurons lost with age and restore what they did?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** Neurons are rarely replaced. If grafts can take over for lost cells, cell loss stops being permanent.
- **Where it stands:** Two early trials in Parkinson's disease (embryonic and iPS-cell-derived dopamine cells, 2025) reported that grafts survived, with no major safety problem. They were not designed to prove benefit.
- **What would settle it:** A controlled trial in which grafted cells survive, connect and give a lasting functional benefit over sham surgery.
- **Needs first:** `delivery-scale`
- **Sources:** [Tabar et al., Nature 2025](https://doi.org/10.1038/s41586-025-08845-y); [Sawamoto et al., Nature 2025](https://doi.org/10.1038/s41586-025-08700-0)

### `muscle-stem-cells`: Why do muscle stem cells stop repairing muscle in old age, and can their function be restored?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Muscle loss with age drives frailty and falls. Knowing whether the stem cells or their surroundings fail decides what a repair has to target.
- **Where it stands:** In mice, very old muscle stem cells switch from a reversible resting state into senescence, and an inflamed niche of senescent cells blunts regeneration.
- **What would settle it:** A treatment that restores muscle regeneration and strength in ordinary old mice, with the mechanism shown.
- **Sources:** [Sousa-Victor et al., Nature 2014](https://doi.org/10.1038/nature13013); [Moiseeva et al., Nature 2022](https://doi.org/10.1038/s41586-022-05535-x)

<a id="nuclear-mutations"></a>

## Cancer-causing nuclear mutations (OncoSENS)

Mutations and epimutations in the nucleus that can start a cancer, and whether the rest of them matter.

### `somatic-mutation-causal`: Do somatic mutations cause aging beyond cancer, or do they only keep time with it?

**Open** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · public data and computation

- **Why it matters:** SENS treats non-cancer mutations as harmless within a lifespan. If they do cause decline, the repair list gets longer and much harder.
- **Where it stands:** Across 16 mammal species, somatic mutation rates fall as lifespan rises, so each species ends life with a similar mutation count. That is a correlation, not a test of cause.
- **What would settle it:** An experiment that changes somatic mutation burden without changing other damage, and shows an effect, or no effect, on aging outcomes.
- **Sources:** [Cagan et al., Nature 2022](https://doi.org/10.1038/s41586-022-04618-z)

### `chip-causal`: Does clonal hematopoiesis cause age-related disease, and would removing the expanded clones help?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · public data and computation

- **Why it matters:** Blood stem cells carrying a mutation take over a growing share of the blood with age. They are a measurable, common form of nuclear-mutation damage.
- **Where it stands:** The clones are linked to more blood cancer, heart disease and death in large cohorts. That shows association; removing the clones has not been tested.
- **What would settle it:** A trial that reduces or removes the clones and lowers heart disease or blood cancer compared with no treatment.
- **Sources:** [Jaiswal et al., NEJM 2014](https://doi.org/10.1056/NEJMoa1408617); [Jaiswal et al., NEJM 2017](https://doi.org/10.1056/NEJMoa1701719)

### `wilt`: Can cancer be prevented by removing telomere maintenance from the body's dividing cells (WILT)?

**Open** as of 2026-12-21 · evidence: idea only · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Every cancer needs a way to keep its telomeres. Taking that ability away is the SENS answer to cancer, and it would need stem-cell top-ups for life.
- **Where it stands:** Proposed in 2005. Widely regarded as the hardest part of SENS. No animal test found.
- **What would settle it:** Mice without telomerase and alternative telomere lengthening in their dividing cells, kept healthy by periodic stem-cell replacement, with less cancer.
- **Needs first:** `delivery-scale`
- **Sources:** [de Grey, Frontiers in Bioscience 2005](https://doi.org/10.2741/1707)

<a id="mito-mutations"></a>

## Mitochondrial mutations (MitoSENS)

Mutations in the small genome inside mitochondria, which some cells then copy until they take over.

### `allotopic-expression`: Can mitochondrial genes be copied into the nucleus as a backup for mutated mitochondrial DNA?

**Partly answered** as of 2026-12-21 · evidence: cells · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** If the cell can make the 13 mitochondrial proteins from nuclear copies, mutations in mitochondrial DNA stop mattering.
- **Where it stands:** Stable nuclear expression of two of the 13 genes (ATP8 and ATP6) rescued function in human cells.
- **What would settle it:** All 13 proteins made from the nucleus, imported and working, rescuing cells and then mice whose mitochondrial copies are broken.
- **Sources:** [Boominathan et al., Nucleic Acids Research 2016](https://doi.org/10.1093/nar/gkw756)

### `mtdna-causal`: Do mitochondrial DNA mutations drive normal aging, or only aging in engineered mice?

**Partly answered** as of 2026-12-21 · evidence: animals · step 1 (measure aging and its damage) · public data and computation

- **Why it matters:** This decides whether MitoSENS is needed at all for an ordinary lifespan.
- **Where it stands:** Mice with an error-prone mitochondrial DNA polymerase age early. Their mutation load is far higher than normal aging produces, so the result does not settle normal aging.
- **What would settle it:** Evidence that the mutation load reached in normal aging, not only in mutator mice, causes cell loss or dysfunction.
- **Sources:** [Trifunovic et al., Nature 2004](https://doi.org/10.1038/nature02517); [Kujoth et al., Science 2005](https://doi.org/10.1126/science.1112125)

### `mito-editing`: Can mitochondrial DNA mutations be corrected in place, in living tissue?

**Partly answered** as of 2026-12-21 · evidence: cells · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** An alternative to backup copies: fix the mitochondrial genome itself.
- **Where it stands:** A CRISPR-free base editor (DdCBE) edited mitochondrial DNA in human cells in 2020. In 2025 an eye-injected base editor corrected an inherited mitochondrial mutation and restored vision in mice; that mutation causes a disease (LHON), not aging.
- **What would settle it:** In-tissue correction of an aging-relevant mitochondrial mutation in adult animals, with function restored.
- **Needs first:** `delivery-scale`
- **Sources:** [Mok et al., Nature 2020](https://doi.org/10.1038/s41586-020-2477-4); [Kim et al., Nature Communications 2025](https://doi.org/10.1038/s41467-025-66600-3)

<a id="senescent-cells"></a>

## Death-resistant cells (ApoptoSENS)

Cells that should die and do not, including senescent cells that pour out inflammatory signals.

### `senolysis-mice`: Does removing senescent cells extend healthy life in mammals?

**Answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** The first test of whether removing one class of damage is enough to matter.
- **Where it stands:** Answered in mice: removing p16Ink4a-positive cells extended median lifespan and delayed age-related decline in two genetic backgrounds. People are a separate question (senolysis-humans).
- **What would settle it:** Lifespan and health gains in ordinary mice when senescent cells are removed.
- **Sources:** [Baker et al., Nature 2016](https://doi.org/10.1038/nature16932)

### `senolysis-humans`: Does clearing senescent cells improve an age-related outcome in a randomized human trial?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** The step from a mouse result to a repair people can use.
- **Where it stands:** Mixed. Dasatinib plus quercetin missed its primary endpoint for bone in postmenopausal women (2024). A small randomized trial in fatty liver disease reported a positive proof of principle (2026). A phase 2b trial of the eye-injected senolytic foselutoclax (UBX1325) in diabetic macular edema missed its non-inferiority primary endpoint against aflibercept (published Dec 4, 2026).
- **What would settle it:** A randomized, placebo-controlled trial that meets its primary endpoint, with evidence that senescent cells were cleared.
- **Needs first:** `senescence-marker`
- **Sources:** [Farr et al., Nature Medicine 2024](https://doi.org/10.1038/s41591-024-03096-2); [Koning et al., Nature Metabolism 2026](https://www.nature.com/articles/s42255-026-01643-4); [Sapieha et al., Aging 2026](https://doi.org/10.18632/aging.206441)

### `senescence-marker`: Is there a reliable way to find and count senescent cells in a living person?

**Partly answered** as of 2026-12-21 · evidence: people · step 1 (measure aging and its damage) · public data and computation

- **Why it matters:** Without it, no trial can show that a senolytic did what it was meant to do.
- **Where it stands:** No single marker defines senescence. In December 2026 a PET tracer for senescence-associated beta-galactosidase ([18F]FPyGal) matched tissue senescence markers in an interim analysis of a phase I/II trial in people with cancer. It has not yet been shown to fall after senolysis, or tested in aging.
- **What would settle it:** A blood test or scan, checked against tissue, that tracks senescent-cell burden and falls after senolysis.
- **Sources:** [Gorgoulis et al., Cell 2019](https://doi.org/10.1016/j.cell.2019.10.005); [Cotton et al., Cell 2026 (online Dec 18)](https://doi.org/10.1016/j.cell.2026.11.032)

### `good-senescence`: Which senescent cells cause harm, and which does the body need?

**Open** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Some senescent cells help wounds heal. A safe repair must remove the harmful ones and spare the rest.
- **Where it stands:** In mice, senescent cells appear briefly at wounds and speed healing by secreting PDGF-AA.
- **What would settle it:** A map of senescent-cell types by tissue, and a treatment that removes harmful types without slowing healing.
- **Needs first:** `senescence-marker`
- **Sources:** [Demaria et al., Developmental Cell 2014](https://doi.org/10.1016/j.devcel.2014.11.012)

<a id="intracellular-aggregates"></a>

## Junk inside cells (LysoSENS)

Waste the cell's recycling system cannot break down, such as lipofuscin and tangles of tau.

### `bioremediation`: Can enzymes borrowed from microbes break down waste that human lysosomes cannot?

**Open** as of 2026-12-21 · evidence: idea only · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Soil microbes digest almost anything, including the oxidized cholesterol and pigments that build up in human cells. Moving those enzymes into lysosomes is the LysoSENS plan.
- **Where it stands:** Microbes that break down candidate targets such as 7-ketocholesterol have been isolated, and their enzymes proposed for delivery to human lysosomes. No animal result was found.
- **What would settle it:** A microbial enzyme delivered to lysosomes in an animal that clears a target waste product and improves the tissue that holds it.
- **Needs first:** `delivery-scale`
- **Sources:** [de Grey et al., Ageing Research Reviews 2005](https://doi.org/10.1016/j.arr.2005.03.008); [Mathieu et al., Microbial Cell Factories 2009](https://doi.org/10.1186/1475-2859-8-21)

### `autophagy-late`: Does boosting the cell's own clean-up (autophagy) extend lifespan in mammals?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** If the existing system can be turned up, some junk never builds up in the first place.
- **Where it stands:** Mice with a mutation that boosts autophagy (Becn1 F121A), and mice fed spermidine, lived longer.
- **What would settle it:** Robust lifespan extension in ordinary mice from boosting autophagy, replicated in another lab.
- **Sources:** [Fernández et al., Nature 2018](https://doi.org/10.1038/s41586-018-0162-7); [Eisenberg et al., Nature Medicine 2016](https://doi.org/10.1038/nm.4222)

### `tau-lowering`: Does lowering tau inside neurons slow neurodegeneration?

**Open** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** Tau tangles inside neurons track memory loss more closely than amyloid does.
- **Where it stands:** An antisense drug (BIIB080, diranersen) lowered tau in spinal fluid in a phase 1b trial in mild Alzheimer's disease. Its phase 2 (CELIA, 416 patients) lowered tau in spinal fluid and on PET at every dose but missed its primary clinical endpoint (May 2026).
- **What would settle it:** A randomized trial that lowers tau and slows clinical decline.
- **Sources:** [Mummery et al., Nature Medicine 2023](https://doi.org/10.1038/s41591-023-02326-3); [NeurologyLive, May 14, 2026: CELIA topline](https://www.neurologylive.com/view/topline-phase-2-celia-results-show-diranersen-misses-primary-end-point-early-ad)

<a id="extracellular-aggregates"></a>

## Junk outside cells (AmyloSENS)

Amyloid that collects between cells, in the brain, the heart and elsewhere.

### `amyloid-removal`: Does removing amyloid-beta from the brain slow Alzheimer's disease?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** The first large human test of removing an extracellular aggregate.
- **Where it stands:** Lecanemab and donanemab cleared plaque and slowed decline modestly in phase 3, with brain swelling and bleeding as side effects.
- **What would settle it:** Phase 3 trials that clear plaque and slow decline by a margin patients notice.
- **Sources:** [van Dyck et al., NEJM 2023](https://doi.org/10.1056/NEJMoa2212948); [Sims et al., JAMA 2023](https://doi.org/10.1001/jama.2023.13239)

### `amyloid-prevention`: Does removing amyloid before symptoms start prevent dementia?

**Open** as of 2026-12-21 · evidence: people · step 5 (rejuvenate older people) · clinical trial

- **Why it matters:** A repair works best before the damage it causes. This is the preventive version of amyloid-removal.
- **Where it stands:** Solanezumab, which removes little plaque, failed in preclinical Alzheimer's disease (A4). Plaque-clearing antibodies are being tested for prevention in separate trials, and no result from those is recorded here yet.
- **What would settle it:** A prevention trial in people with amyloid and no symptoms that clears it and lowers later dementia.
- **Needs first:** `amyloid-removal`
- **Sources:** [Sperling et al., NEJM 2023](https://doi.org/10.1056/NEJMoa2305032)

### `ttr-removal`: Can transthyretin amyloid, common in the very old, be cleared from the heart?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** Transthyretin amyloid builds up in the heart with age and has been proposed as a cause of death in supercentenarians, so it may cap lifespan after other repairs.
- **Where it stands:** Tafamidis stabilizes transthyretin and lowered deaths in cardiomyopathy. That stops new amyloid; it does not remove old amyloid. A depleting antibody (NI006) reduced amyloid on imaging in phase 1.
- **What would settle it:** A drug that removes cardiac transthyretin amyloid and improves heart function or survival in a randomized trial.
- **Sources:** [Maurer et al., NEJM 2018](https://doi.org/10.1056/NEJMoa1805689); [Garcia-Pavia et al., NEJM 2023](https://doi.org/10.1056/NEJMoa2303765); [Coles and Young, Preventive Medicine 2012](https://doi.org/10.1016/j.ypmed.2012.03.003)

<a id="crosslinks"></a>

## Stiffening cross-links (GlycoSENS)

Sugar-made bonds, glucosepane above all, that tie long-lived proteins together and stiffen arteries and skin. Not one of the twelve 2023 hallmarks.

### `glucosepane-breaker`: Can glucosepane cross-links be broken in living tissue?

**Open** as of 2026-12-21 · evidence: idea only · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Glucosepane is the most common cross-link in long-lived human collagen. Nothing the body makes removes it.
- **Where it stands:** Synthetic glucosepane (2015) and antibodies against it (2020) now exist as research tools. No peer-reviewed report of breaking it in living tissue was found.
- **What would settle it:** An enzyme or drug that cleaves glucosepane in animal tissue and makes it less stiff.
- **Needs first:** `crosslink-measure`
- **Sources:** [Draghici et al., Science 2015](https://doi.org/10.1126/science.aac9655); [Streeter et al., ACS Chemical Biology 2020](https://doi.org/10.1021/acschembio.0c00093)

### `crosslink-measure`: Can glucosepane be measured in a living person's tissue?

**Open** as of 2026-12-21 · evidence: cells · step 1 (measure aging and its damage) · lab work

- **Why it matters:** A cross-link breaker cannot be tested in people without a way to see the cross-links fall.
- **Where it stands:** Antibodies can detect glucosepane in tissue sections. No measure for a living person was found.
- **What would settle it:** A non-invasive or minimally invasive measure that tracks glucosepane in tissue samples.
- **Sources:** [Streeter et al., ACS Chemical Biology 2020](https://doi.org/10.1021/acschembio.0c00093)

### `crosslink-stiffness`: Does breaking cross-links make aging arteries less stiff?

**Partly answered** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** Stiff arteries raise blood pressure and strain the heart. They are one of the most direct costs of cross-linking.
- **Where it stands:** Alagebrium improved arterial compliance in a small trial in older adults. It acts on other cross-links, not glucosepane, and was never approved.
- **What would settle it:** A randomized trial of a cross-link breaker that lowers arterial stiffness and blood pressure.
- **Needs first:** `glucosepane-breaker`
- **Sources:** [Kass et al., Circulation 2001](https://doi.org/10.1161/hc3801.097806)

<a id="epigenetic"></a>

## Lost epigenetic information

Changes in which genes are switched on, which partial reprogramming tries to reset. Not one of the seven SENS classes.

### `epigenetic-cause`: Is loss of epigenetic information a cause of aging, or a result of other damage?

**Partly answered** as of 2026-12-21 · evidence: animals · step 1 (measure aging and its damage) · public data and computation

- **Why it matters:** If it is a cause, resetting it could undo many kinds of decline at once. If it is a result, resetting it treats a symptom.
- **Where it stands:** One lab's mice with induced DNA breaks (ICE mice) showed epigenetic drift and signs of aging that reprogramming partly reversed. Others dispute how far that generalizes.
- **What would settle it:** Independent replication that inducing epigenetic disruption alone produces aging, and that reversing it restores function.
- **Sources:** [Yang et al., Cell 2023](https://doi.org/10.1016/j.cell.2022.12.027)

### `reprogramming-lifespan`: Does partial reprogramming extend lifespan in ordinary old mammals?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** The strongest single rejuvenation claim in mice. If it holds, it is a candidate component of robust mouse rejuvenation.
- **Where it stands:** It extended life in progeroid mice (2016) and reversed molecular aging markers in normal mice (2022). A small company-run study reported longer remaining life in very old normal mice (2024).
- **What would settle it:** Lifespan extension in ordinary old mice from partial reprogramming, replicated by an independent lab, in both sexes.
- **Sources:** [Ocampo et al., Cell 2016](https://doi.org/10.1016/j.cell.2016.11.052); [Browder et al., Nature Aging 2022](https://doi.org/10.1038/s43587-022-00183-2); [Macip et al., Cellular Reprogramming 2024](https://doi.org/10.1089/cell.2023.0072)

### `reprogramming-human`: Can partial reprogramming be given to people safely, in one tissue at first?

**Open** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · clinical trial

- **Why it matters:** The reprogramming factors can cause tumors. A safe first use in one tissue opens the way to more.
- **Where it stands:** ER-100, for optic neuropathies, is the first registered, regulator-cleared trial of partial reprogramming. It is in phase 1, with early safety data reported by the company (Oct 8, 2026). Outside any registered trial, a company reports giving an intranasal reprogramming gene therapy to five patients in February to April 2026, with no independent data (Nov 24, 2026).
- **What would settle it:** A completed phase 1 with safety data, followed by a controlled trial with a functional benefit.
- **Needs first:** `reprogramming-lifespan`, `delivery-scale`
- **Sources:** [ClinicalTrials.gov NCT07290244](https://clinicaltrials.gov/study/NCT07290244); [Life Biosciences, Oct 8, 2026](https://www.lifebiosciences.com/life-biosciences-announces-first-in-human-data-from-ongoing-phase-1-trial-evaluating-er-100-in-optic-neuropathies/); [Triple Helix Science, Nov 24, 2026 (company release)](https://www.einpresswire.com/article/958534081/triple-helix-science-reports-first-yamanaka-factor-gene-therapy-delivered-into-the-human-brain)

<a id="signals"></a>

## Signals and inflammation

What travels between cells and tissues: blood factors, inflammatory signals, the gut's microbes.

### `young-blood`: Do factors carried in blood cause tissue aging, or reverse it, and which ones?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** If aging is partly broadcast through the blood, a few signals could be a lever over many tissues.
- **Where it stands:** Joining young and old mice rejuvenated old stem cells (2005). Later work found that old blood inhibits more than young blood rejuvenates. Specific factors remain disputed.
- **What would settle it:** Specific factors identified, whose removal or addition changes aging in several tissues, replicated in other labs.
- **Sources:** [Conboy et al., Nature 2005](https://doi.org/10.1038/nature03260); [Rebo et al., Nature Communications 2016](https://doi.org/10.1038/ncomms13363)

### `inflammation-signal`: Can blocking a single inflammatory signal extend healthy lifespan in mammals?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Chronic inflammation links many damage classes. A single shared signal would be a broad target.
- **Where it stands:** Blocking IL-11 extended median lifespan in both sexes of mice, started in old age (2024).
- **What would settle it:** Lifespan extension in ordinary mice from blocking one signal, replicated, in both sexes.
- **Sources:** [Widjaja et al., Nature 2024](https://doi.org/10.1038/s41586-024-07701-9)

### `microbiome-cause`: Does the aging gut microbiome drive age-related decline, and does restoring a young one help?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · lab work

- **Why it matters:** Gut microbes change with age and talk to the immune system. If they drive decline, they are among the easiest parts of the body to replace.
- **Where it stands:** In the short-lived turquoise killifish, transferring gut microbes from young fish to middle-aged fish extended lifespan. That has not been shown in mammals.
- **What would settle it:** Transfer of young microbiota that extends healthy lifespan in old mammals, replicated, with the active microbes identified.
- **Sources:** [Smith et al., eLife 2017](https://doi.org/10.7554/eLife.27014)

<a id="measurement"></a>

## Measurement

Ways to tell, quickly and without waiting for deaths, whether aging or a kind of damage has changed.

### `clock-predicts`: Can a molecular measure of biological age predict death and disease better than age does, across cohorts and lab platforms?

**Partly answered** as of 2026-12-21 · evidence: people · step 1 (measure aging and its damage) · public data and computation · bench block `measure-damage`

- **Why it matters:** A readout that works on every cohort is the first tool any trial of a repair needs.
- **Where it stands:** DNA-methylation clocks estimate age across tissues (2013), and later clocks predict mortality in cohorts (GrimAge 2019, DunedinPACE 2022). Results vary by platform and population.
- **What would settle it:** A measure trained on one cohort that predicts mortality in independent cohorts and platforms better than age and standard risk factors.
- **Sources:** [Horvath, Genome Biology 2013](https://doi.org/10.1186/gb-2013-14-10-r115); [Lu et al., Aging 2019](https://doi.org/10.18632/aging.101684); [Belsky et al., eLife 2022](https://doi.org/10.7554/eLife.73420)

### `surrogate-endpoint`: If a treatment moves a biological-age measure, does it change how long or how well people live?

**Open** as of 2026-12-21 · evidence: people · step 1 (measure aging and its damage) · public data and computation

- **Why it matters:** This is the step that turns a biomarker into a trial endpoint. It is what would let a rejuvenation trial take months instead of decades.
- **Where it stands:** Expert reviews in 2023 and 2024 found no aging biomarker yet validated as a surrogate endpoint.
- **What would settle it:** Trials in which the change in the measure predicts the change in outcomes, the standard for validating a surrogate endpoint.
- **Needs first:** `clock-predicts`
- **Sources:** [Moqri et al., Cell 2023](https://doi.org/10.1016/j.cell.2023.08.003); [Moqri et al., Nature Medicine 2024](https://doi.org/10.1038/s41591-023-02784-9)

### `damage-panel`: Can each of the seven damage classes be measured in a living person?

**Open** as of 2026-12-21 · evidence: people · step 1 (measure aging and its damage) · public data and computation

- **Why it matters:** A repair trial needs a readout of the damage it targets, not only of aging overall.
- **Where it stands:** Some classes have partial readouts, such as amyloid imaging and clonal hematopoiesis in blood. Others, such as glucosepane and senescent-cell burden, have none in living people.
- **What would settle it:** A validated, non-invasive or minimally invasive readout for each class.
- **Needs first:** `senescence-marker`, `crosslink-measure`
- **Sources:** [Moqri et al., Cell 2023](https://doi.org/10.1016/j.cell.2023.08.003)

### `mortality-forecast`: How well can future death rates by age be forecast from past rates?

**Partly answered** as of 2026-12-21 · evidence: people · step 1 (measure aging and its damage) · scored task on this bench · bench block `measure-mortality`

- **Why it matters:** Detecting a population-level change from rejuvenation means first knowing what death rates would have been without it.
- **Where it stands:** Lee-Carter (1992) is the standard baseline. Open Aging Bench scores forecasts of European death rates in two open tasks.
- **What would settle it:** Not one answer: a running record of the best forecast, scored on years the method never saw.
- **Sources:** [Lee and Carter, JASA 1992](https://doi.org/10.1080/01621459.1992.10475265); [Open Aging Bench leaderboard](https://github.com/Flygon-LC/open-aging-bench/blob/main/results/LEADERBOARD.md)

### `late-mortality`: Does the human death rate keep rising at the oldest ages, or level off?

**Partly answered** as of 2026-12-21 · evidence: people · step 1 (measure aging and its damage) · public data and computation · bench block `measure-mortality`

- **Why it matters:** A plateau after 105 would mean human aging already slows at the end. That is evidence about how fixed the Gompertz slope is.
- **Where it stands:** Italian data showed a plateau after 105 (2018). Critics argue that age-reporting errors can create a plateau. It is still disputed.
- **What would settle it:** A reanalysis of validated records of people aged 105 and over that settles whether the rate plateaus, holding up to criticism of data quality.
- **Sources:** [Barbi et al., Science 2018](https://doi.org/10.1126/science.aat3119)

### `causal-order`: Which kinds of damage come first, and which drive the others?

**Open** as of 2026-12-21 · evidence: animals · step 1 (measure aging and its damage) · public data and computation

- **Why it matters:** If one class drives several others, repairing it first buys the most. If they are independent, all seven have to be repaired.
- **Where it stands:** The 2023 hallmarks review describes the hallmarks as tightly linked and does not settle their causal order.
- **What would settle it:** Experiments that repair one class and measure the effect on the others over time.
- **Needs first:** `damage-panel`
- **Sources:** [López-Otín et al., Cell 2023](https://doi.org/10.1016/j.cell.2022.11.001)

<a id="integration"></a>

## Combination and translation

Putting repairs together, moving them from mice to people, and the limits on how far they can go.

### `itp-robust`: Which drugs extend mouse lifespan reliably across sites and in both sexes?

**Partly answered** as of 2026-12-21 · evidence: animals · step 2 (repair each damage class in mice) · public data and computation · bench block `replicate-lifespan`

- **Why it matters:** Robust single results are the parts list for combinations. Results that fail to replicate are traps.
- **Where it stands:** Rapamycin extends lifespan even when started late in life, in both sexes. Several other compounds work in males only, and some earlier positives did not replicate.
- **What would settle it:** A list of compounds that extend lifespan in the Interventions Testing Program's genetically mixed mice at three sites, by sex, with the raw data reanalysed.
- **Sources:** [Harrison et al., Nature 2009](https://doi.org/10.1038/nature08221); [Mouse Phenome Database: ITP data](https://phenome.jax.org/centers/ITP); [Korstanje et al., GeroScience 2026](https://doi.org/10.1007/s11357-026-02201-2)

### `rmr`: Can a combination of repairs, started at 18 months, add a year to both mean and maximum mouse lifespan?

**Open** as of 2026-12-21 · evidence: animals · step 3 (robust mouse rejuvenation) · lab work

- **Why it matters:** This is the proof of concept: aging in a mammal treated as damage to be repaired, with a result too large to dismiss.
- **Where it stands:** The LEV Foundation's first combination study (four interventions) began in early 2023. No peer-reviewed lifespan result was found. The foundation reports an interim result dominated by rapamycin in females.
- **What would settle it:** The LEV Foundation's robust mouse rejuvenation criteria met in a published, replicated study.
- **Needs first:** `itp-robust`, `senolysis-mice`, `reprogramming-lifespan`
- **Sources:** [LEV Foundation, Robust Mouse Rejuvenation study 1](https://www.levf.org/projects/robust-mouse-rejuvenation-study-1); [LEV Foundation, Breaking the Ceiling](https://www.levf.org/breaking-the-ceiling-of-longevity-research)

### `second-species`: Does a drug that extends mouse lifespan also extend lifespan in a larger, longer-lived mammal?

**Open** as of 2026-12-21 · evidence: animals · step 3 (robust mouse rejuvenation) · clinical trial

- **Why it matters:** Mice are short-lived and easy to fix. A second species is the bridge to people.
- **Where it stands:** The Dog Aging Project runs a rapamycin trial in companion dogs. Loyal's dog drug LOY-002 is not yet approved.
- **What would settle it:** A completed, controlled lifespan study in dogs or primates.
- **Needs first:** `itp-robust`
- **Sources:** [Creevy et al., Nature 2022](https://doi.org/10.1038/s41586-021-04282-9); [Loyal, Feb 11, 2026](https://loyal.com/posts/series-c-announcement)

### `mouse-to-human`: Do drugs that extend mouse lifespan slow aging in people?

**Open** as of 2026-12-21 · evidence: people · step 5 (rejuvenate older people) · clinical trial

- **Why it matters:** Everything above step 3 depends on mouse results carrying over to people.
- **Where it stands:** PEARL (low-dose rapamycin, 1 year) did not meet its primary endpoint. TAME (metformin) has not launched.
- **What would settle it:** A randomized trial in older adults that meets a primary endpoint on aging as a whole, such as multimorbidity, a validated measure, or deaths.
- **Needs first:** `surrogate-endpoint`, `aging-endpoint`
- **Sources:** [Moel et al., Aging 2025](https://doi.org/10.18632/aging.206235); [ClinicalTrials.gov NCT04488601](https://clinicaltrials.gov/study/NCT04488601)

### `dietary-restriction`: Does eating less slow aging in primates and in people?

**Partly answered** as of 2026-12-21 · evidence: people · step 5 (rejuvenate older people) · public data and computation

- **Why it matters:** The oldest lifespan intervention in animals. It is the benchmark that any drug for aging is compared against.
- **Where it stands:** A joint analysis of the two rhesus monkey studies found benefits to health and survival. In people, two years of moderate restriction (CALERIE) slowed one methylation measure of the pace of aging, DunedinPACE.
- **What would settle it:** Consistent primate lifespan data, and human trials showing slower aging on validated measures.
- **Sources:** [Mattison et al., Nature Communications 2017](https://doi.org/10.1038/ncomms14063); [Waziry et al., Nature Aging 2023](https://doi.org/10.1038/s43587-022-00357-y)

### `delivery-scale`: Can a gene or cell therapy reach enough cells of an adult body, and be given more than once?

**Open** as of 2026-12-21 · evidence: people · step 4 (repair damage in people) · lab work

- **Why it matters:** Allotopic expression, bioremediation, reprogramming and WILT all assume a delivery method that does not exist yet.
- **Where it stands:** AAV vectors work in some tissues, but immunity to the vector usually rules out a second dose.
- **What would settle it:** A vector or method that reaches most cells of a target tissue in adults and can be re-dosed without immune rejection.
- **Sources:** [Wang, Tai and Gao, Nature Reviews Drug Discovery 2019](https://doi.org/10.1038/s41573-019-0012-9)

### `aging-endpoint`: What endpoint would a regulator accept for a drug that treats aging itself?

**Open** as of 2026-12-21 · evidence: idea only · step 5 (rejuvenate older people) · clinical trial

- **Why it matters:** Aging is not a recognized indication. Without an accepted endpoint, no aging drug can be approved as one.
- **Where it stands:** TAME was designed to use delayed multimorbidity as its endpoint. It has not launched.
- **What would settle it:** A regulator's accepted endpoint for a trial targeting aging, such as delayed onset of several age-related diseases.
- **Needs first:** `surrogate-endpoint`
- **Sources:** [Barzilai et al., Cell Metabolism 2016](https://doi.org/10.1016/j.cmet.2016.05.011)

### `lifespan-limit`: Is there a fixed upper limit to human lifespan?

**Open** as of 2026-12-21 · evidence: people · step 6 (longevity escape velocity) · public data and computation

- **Why it matters:** If there is a hard ceiling, repairs can only compress illness under it. If there is none, they can raise it.
- **Where it stands:** One analysis argued that the maximum reported age at death stopped rising around 1995 (2016). Another argued that radical life extension is implausible this century without slowing aging itself (2024). Both describe untreated populations.
- **What would settle it:** Not a data question alone: a limit is disproved by a treatment that raises the maximum, not by records of untreated people.
- **Sources:** [Dong, Milholland and Vijg, Nature 2016](https://doi.org/10.1038/nature19793); [Olshansky et al., Nature Aging 2024](https://doi.org/10.1038/s43587-024-00702-3)

### `escape-velocity`: Can repairs be improved faster than damage builds up, so remaining life expectancy rises by more than a year per year?

**Open** as of 2026-12-21 · evidence: idea only · step 6 (longevity escape velocity) · public data and computation

- **Why it matters:** This is the point at which aging stops being a countdown, even before any single repair is perfect.
- **Where it stands:** Proposed in 2004 as a threshold, not yet a measurement.
- **What would settle it:** Observed remaining life expectancy at older ages rising faster than one year per year in treated populations.
- **Needs first:** `rmr`, `mouse-to-human`
- **Sources:** [de Grey, PLoS Biology 2004](https://doi.org/10.1371/journal.pbio.0020187)

### `negligible-senescence`: Can the human death rate be made to stop rising with age, as the naked mole-rat's does?

**Open** as of 2026-12-21 · evidence: animals · step 6 (longevity escape velocity) · public data and computation

- **Why it matters:** This is the goal itself, stated as a number: a flat Gompertz curve.
- **Where it stands:** Shown to be possible in a mammal: the naked mole-rat's death rate does not rise with age. Not achieved by any treatment.
- **What would settle it:** A treated population whose age-specific death rates stop rising, measured as the mortality-rate doubling time going to infinity.
- **Needs first:** `escape-velocity`, `lifespan-limit`
- **Sources:** [Ruby, Smith and Buffenstein, eLife 2018](https://doi.org/10.7554/eLife.31157); [Jones et al., Nature 2014](https://doi.org/10.1038/nature12789)

## Changing this list

Open a pull request that edits `questions/questions.json` and runs `python3 -I tools/build_questions.py`. A status change needs a new `statusAsOf` and a source that supports it, and the pull request should say why. A new question needs a source, a test for what would settle it, and a step on the ladder. Research, not medical advice.

