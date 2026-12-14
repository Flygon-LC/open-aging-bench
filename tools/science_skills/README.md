# Agentic Science & Kinetic Parameter Extraction Pipeline

Tools for compiling primary-source biological and aging constants for Flygon Labs Phase 3–6 simulators (`kinetics/constants.json`), backed by immutable query provenance (`kinetics/provenance/`).

## Rules

1. **Never insert LLM-recalled constants.** Every numeric value in `kinetics/constants.json` must be verified directly from an opened primary paper, table, figure, or primary database record logged in `kinetics/provenance/`.
2. **Never mix species or cell types.** Mouse vs. human, and fibroblast vs. stem-cell vs. purified-enzyme constants must stay in separate entries with explicit `organism`, `cell_type`, and `assay_method` metadata.
3. **Separate Evidence Class.** Record `execution_track` and `evidence_timing` independently in every entry (`governance/INTEGRITY.md`).

## Workflow

### 1. Query Primary Biological Databases (DeepMind Science Skills / E-utilities / UniProt)

Log immutable SHA-256 query provenance before recording any constant:

```sh
python3 -I tools/science_skills/provenance.py fetch --source uniprot --query O14746
python3 -I tools/science_skills/provenance.py fetch --source pubmed --query 31420678 --mode xml
python3 -I tools/science_skills/provenance.py fetch --source pmc --query PMC6743241
python3 -I tools/science_skills/provenance.py fetch --source pubchem --query 5743
python3 -I tools/science_skills/provenance.py fetch --source clinvar --query 12345
python3 -I tools/science_skills/provenance.py fetch --source alphafold --query O14746
```

Each query computes `response_sha256` over the raw response bytes, stores compact structured metadata plus `log_sha256` in `kinetics/provenance/<log_id>.json`, and avoids checking large raw XML/JSON dumps into git.

### 2. NotebookLM + Gemini Deep Research Literature Extraction

For kinetic rates reported in PDF tables/supplements (telomere shortening bp/division, TERT/TERC catalytic parameters, shelterin $K_d$, Pol $\alpha/\delta/\varepsilon$ fidelity, MMR efficiency, SASP cytokine half-lives, Gompertz parameters):

1. Ground Gemini Deep Research / NotebookLM exclusively on downloaded primary papers and open-access PMC XML.
2. Require every extracted parameter to include exact units, numeric uncertainty (`ci95` / `sd` / `sem` / `range` / `exact` / `bounds`), `organism`, `cell_type`, `assay_method`, `doi`, and `source_ref` (table/figure/section).
3. Open the cited primary source directly and confirm the exact figure/table value before appending to `kinetics/constants.json`.

### 3. Validate Schema & Provenance Integrity

Run the validator (no target minimum for incremental PRs; `--min-count 50` required before closing Flow card `#15331`):

```sh
python3 -I tools/science_skills/validate_kinetics.py
python3 -I tools/science_skills/validate_kinetics.py --min-count 50
python3 -I tools/science_skills/provenance.py verify
```

## UAT Gate Before Closing `#15331`

- Reach $\ge 50$ primary-source constants across telomeres, telomerase, shelterin, DNA polymerases/repair, SASP, and Gompertz parameters (`--min-count 50` passes 100%).
- Spot-check 15 random constants in `kinetics/constants.json` directly against their opened primary papers/records.
