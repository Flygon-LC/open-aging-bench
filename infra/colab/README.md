# Flygon Labs Colab Ultra Compute Harness

This directory provides a reproducible, budget-guarded compute harness for running `open-aging-bench` evaluations, bio foundation-model benchmarks, fine-tuning jobs, and simulations on Google AI Ultra Colab (with Drive caching and GCP/Vertex overflow documented in [`../gcp/VERTEX_PLAYBOOK.md`](../gcp/VERTEX_PLAYBOOK.md)).

## Google Drive Ultra Layout

All persistent artifacts on Google Drive Ultra live under a single root (`DRIVE_ROOT=/content/drive/MyDrive/flygon-labs`):

```text
/content/drive/MyDrive/flygon-labs/
├── datasets/       # Pinned public datasets and derived preprocessed splits
├── weights/        # Cached model weights and fine-tuned checkpoints
├── runs/           # Timestamped run directories (<run_id>/run_manifest.json + logs + outputs)
└── commitments/    # Track B prospective SHA-256 commitment manifests
```

### Local-Disk Staging Rule

Never stream multi-terabyte corpora (such as Tahoe-100M-scale matrices) directly over the Drive FUSE mount during training or heavy evaluation. Stage active shards onto local VM NVMe/SSD scratch (`/tmp/flygon-work` or `/content/work`) first, verify SHA-256 digests, run the job, and copy final checkpoints and manifests back to Drive.

## Colab Secrets Handling

Store credentials in Colab Secrets (`google.colab.userdata`) or environment variables at runtime only:

- `HF_TOKEN`
- `ALPHA_GENOME_API_KEY`
- GCP service account / project references (stored via Secret Manager on GCP; never committed as JSON key files)

Rules enforced by `manifest.py` and `launch.py`:
- Never hardcode or print tokens in notebooks, console logs, run manifests, or Flow cards.
- Every run output and manifest is scanned with `scan-secrets` before finalizing.

## Running Jobs

1. Interactive / Colab Background Execution (`infra/colab/bootstrap.ipynb`):
   - Set the parameter cell (`CARD_ID`, `ACCELERATOR`, `SEED`, `EXECUTION_TRACK`, `EVIDENCE_TIMING`, `ESTIMATED_CU`, `MONTH_CU_SPENT`, `JOB_CMD`).
   - Treat Colab Ultra's 24-hour background runtime as an **upper limit to measure**, not a guarantee: write periodic checkpoints with `CheckpointManager`, record whether preemption occurred (`preempted`), resume automatically on restart, and log remaining Compute Units (`cu_remaining`).
2. CLI Launcher (`infra/colab/launch.py`):
   ```sh
   python3 -I infra/colab/launch.py run \
     --card-id 15328 \
     --accelerator L4 \
     --seed 42 \
     --execution-track track_a_offline \
     --evidence-timing retrospective \
     --estimated-cu 2.0 \
     --month-cu-spent 0.0 \
     --output-dir /tmp/flygon-smoke \
     --smoke-steps 3
   ```
   Validate a manifest or scan files for leaked tokens:
   ```sh
   python3 -I infra/colab/launch.py validate-manifest /tmp/flygon-smoke/run_manifest.json
   python3 -I infra/colab/launch.py scan-secrets infra/colab infra/gcp
   ```

## Governance & Budget

- Read [`BUDGET.md`](BUDGET.md) before launching GPU/TPU runs (`L4` / `A100-40GB` default; `H100`, `G4`, and `TPU` require a written exception).
- Follow `governance/INTEGRITY.md` (when merged): always record `execution_track` and `evidence_timing` separately, never leak restricted cohorts to public repos, and keep Ari Bradshaw's approval gates in place for public claims, external submissions, spend, and live assays.
