# Flygon Labs Research Integrity Policy

- Version: `1.0.0`
- Effective: `2026-12-14`
- Applies to: `Flygon-LC/open-aging-bench` and downstream Flygon Labs aging benchmarks, model evaluations, simulators, and data catalogs.

## Scope and Inheritance

Every Flygon Labs aging task, benchmark run, model evaluation, kinetic parameter table, and simulator inherits this policy. Compliance is a prerequisite for opening a public benchmark task or publishing an evaluation claim.

Research outputs measure biological and computational hypotheses against pinned data and explicit metrics. Longevity escape velocity and negligible senescence are long-term research objectives, never delivery dates or guaranteed outcomes.

## Evidence Class

Every benchmark result, model evaluation, and simulator validation must record its evidence class as **two independent, orthogonal fields** that are never collapsed into a single badge or label:

1. **`execution_track`**
   - `track_a_offline`: executed inside an offline container (`--network none`, read-only input mounts, no secrets, held-out ground truth kept outside the container).
   - `track_b_hosted`: executed via a hosted API or external managed inference service.
2. **`evidence_timing`**
   - `retrospective`: evaluated on data that was already public or released prior to the prediction run.
   - `prospective`: evaluated on data that was not yet public when the prediction digest, model revision, and inputs hash were locked.

**A hash is not a timestamp.** Computing a SHA-256 digest alone does not establish `prospective` status. Prospective evidence requires an externally timestamped pre-unblinding commitment (for example, a merged git commit or public registry entry recorded before target release). A retrospective run on GEO or any already-published dataset must never be labeled `prospective`.

## Data-Use Rights and Contamination

### Separate Permission Fields

Every dataset, lakehouse entry, and task record must declare **all seven permissions separately** using one of `allowed`, `restricted`, `prohibited`, `not_applicable`, or `unknown`, accompanied by a `license_summary` and primary source citation:

1. `access` — reading or downloading the source data.
2. `processing` — transforming, normalizing, or computing derived features/scores.
3. `redistribution` — republishing snapshots or derived tables in public repositories or bundles.
4. `training` — using the data to fit or fine-tune model parameters.
5. `derivative_weights` — releasing or sharing model checkpoints trained or tuned on the data.
6. `hosted_inference` — serving a model or scoring endpoint backed by or derived from the data.
7. `public_outputs` — publishing benchmark scores, aggregated metrics, or prediction digests.

Any task transitioning to `status: "open"` on Open Aging Bench must have `allowed` recorded for `access`, `processing`, `redistribution`, and `public_outputs` (with no `unknown` status on those public-task rights).

### Model Contamination Audit

Every model evaluation must record `(model, version, split)` contamination status as one of:

- `verified-disjoint` — primary documentation confirms the evaluation split and its donors/studies are excluded from pre-training and fine-tuning.
- `known-overlap` — the evaluation dataset or overlapping donors/studies appear in the model's training corpus.
- `unknown` — training composition cannot be verified (including unpublished training-sample lists, which default to potentially contaminated rather than waiting indefinitely on disclosure).
- `ineligible` — disqualified for the claimed evaluation split due to leakage or licensing conflict.

An `unknown` training corpus must **never** be labeled `uncontaminated` or used to claim `zero-shot` generalization.

## Privacy and Restricted Cohorts

- Identifiable human data and DUA- or registration-gated raw cohorts (such as UK Biobank, All of Us, or restricted longitudinal registries) must never enter public git repositories or redistributable bundles.
- Donor, study, and cell-line split isolation must be enforced across training and held-out folds.
- Held-out scored values must remain completely outside submission sandboxes.

## Biosecurity and Medical-Advice Ban

- Designing, optimizing, or sharing pathogen, toxin, or dual-use biological sequences is strictly out of scope and prohibited.
- No computational score, benchmark ranking, model output, or simulator trajectory may be presented as medical advice, clinical guidance, a treatment recommendation, or proof that human aging has been solved.

## Release Approval

Recorded approval from the Flygon Labs maintainer (`aribradshaw`) is required before:

- Transitioning any task to `status: "open"` on Open Aging Bench.
- Publishing external research claims, leaderboard announcements, or model comparisons.
- Submitting external competition entries, grants, preprints, or consortia proposals.
- Authorizing compute exceptions (`H100`, `G4`, `TPU`), paid cloud/API spend, material orders, or live wet-lab assays.

## Enforcement

Repository compliance is verified outside any submission sandbox with:

```sh
python3 -I tools/check_integrity.py
```

Standalone card, dataset, or evaluation governance manifests are checked with:

```sh
python3 -I tools/check_integrity.py --manifest path/to/manifest.json
```

The checker fails closed on any task with `status: "open"` that lacks a documented data-rights, evidence-class, privacy, biosecurity, and release-approval decision in `governance/task-rights.json` (or inline in `task.json`).
