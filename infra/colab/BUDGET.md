# Colab Ultra Compute Unit Budget Policy

Google AI Ultra provides 1,000–2,000 monthly Colab Compute Units (CUs) plus monthly GCP/Gemini credits. This policy prevents accidental burn on oversized accelerators and gives downstream simulation and model cards explicit budget targets to cite.

## Monthly Ceiling & Approval Gates

- **Default monthly CU ceiling:** `1000.0` CU/month (hard guard enforced by `infra/colab/manifest.py` and `infra/colab/launch.py`).
- **Soft warning threshold:** `700.0` CU/month — pause non-urgent sweeps and review queued work before continuing.
- **Exception & ceiling increases:** Raising the ceiling above `1000.0` CU or running a restricted accelerator requires a written exception approved by Ari Bradshaw (`aribradshaw`).

## Accelerator Tier Policy

| Tier | Accelerators | Policy |
|---|---|---|
| Default evaluation & inference | `CPU`, `T4`, `L4`, `A100-40GB` | Allowed within monthly CU ceiling; default to `L4` or `A100-40GB` unless VRAM requires larger. |
| Restricted high-burn hardware | `H100`, `G4`, `TPU` | **Requires a written exception** (`--exception-reason` + `--exception-approver`) before `launch.py` will run. Never burn on smoke tests or small scripts. |

## Per-Phase Compute Unit Budget Allocation

Later cards in Phases 0–6 must cite their phase row and stay within the allocated CU envelope unless an approved exception is recorded:

| Phase | Program Scope | Preferred Accelerator | Target Monthly / Phase CU Budget | Overflow Path |
|---|---|---|---|---|
| Phase 0 (`#15328`–`#15332`) | Harness smoke tests, lakehouse SHA-256 verification, offline sandbox CPU/GPU checks | `CPU` / `L4` | `30` CU | Local CPU / GitHub CI |
| Phase 1 (`#15333`–`#15336`) | Independent CellGemma (`e4b`) evals, multi-model Colab benchmark suite (C2S-Scale, Arc State, Evo 2, TxGemma, Boltz-2) | `L4` / `A100-40GB` | `220` CU | Vertex AI / GCP Batch (`#15328`) for AlphaGenome 2 API or large sweeps |
| Phase 2 (`#15337`–`#15344`) | SENS class empirical benchmark baselines and model runs | `L4` / `A100-40GB` | `150` CU | Local sandbox / Vertex AI Batch |
| Phase 3 (`#15345`–`#15375`) | Mechanistic DNA/telomere simulators & AI-to-kinetics calibration sweeps | `CPU` / `L4` | `150` CU | GCP Batch CPU pools |
| Phase 4 (`#15350`–`#15376`) | AgingCellGemma fine-tuning, fast distilled neural surrogate, multi-modal aging model | `A100-40GB` (`H100`/`TPU` w/ written exception) | `250` CU | Vertex AI CustomJob |
| Phase 5 (`#15354`–`#15358`) | 3D Vivarium + PhysiCell multicellular tissue simulations & Gymnasium RL control | `L4` / `A100-40GB` | `120` CU | GCP Batch multi-node CPU/GPU |
| Phase 6 (`#15359`–`#15363`) | Multi-organ organism twin calibration, ITP predictions & combination Pareto search | `CPU` / `A100-40GB` | `80` CU | GCP Batch |

*Total baseline envelope: 1,000 CU across active phased allocation (enforced per monthly cycle against `month_cu_spent + estimated_cu <= 1000.0`).*
