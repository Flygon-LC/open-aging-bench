# GCP & Vertex AI Overflow Playbook

Use Google Cloud / Vertex AI monthly credits from Google AI Ultra when a workload exceeds Colab Ultra limits or requires managed endpoints:

1. **Hosted / self-deployed endpoints** (e.g., AlphaGenome 2 evaluation runs or API-backed Track B comparisons).
2. **Overflow batch sweeps** that would exceed the 24-hour Colab background ceiling or the monthly Colab CU budget.
3. **Large-VRAM or multi-worker training** (Phase 4 AgingCellGemma fine-tuning or Phase 5–6 multi-seed sweeps) after Ari approves the spend and written exception.

## 1. Project & Billing Guardrails

- Keep a dedicated GCP project for Flygon Labs workloads with **Billing Budgets & Alerts** set at 50%, 80%, and 100% of the monthly Ultra credit allowance.
- **Approval gate:** Do not launch paid Vertex AI endpoints, persistent GPUs, or Batch sweeps beyond free/credit allowances without Ari Bradshaw's recorded approval.

## 2. Credentials & Secret Manager

- **Never** export or store raw GCP service account JSON keys inside git repositories, Drive folders, or notebooks.
- Store external keys (`HF_TOKEN`, `ALPHA_GENOME_API_KEY`) in **Google Cloud Secret Manager** and grant the job runner service account `roles/secretmanager.secretAccessor` only on the required secret versions.
- For Colab-to-GCS staging, use short-lived OAuth credentials (`gcloud auth login` / Workload Identity) rather than long-lived key files.

## 3. Staging Data in Cloud Storage

- Keep a regional bucket matched to the compute region (e.g., `us-central1`) to avoid cross-region egress charges.
- Stage only license-cleared public or authorized datasets; never upload DUA-restricted cohorts into public or unencrypted buckets.
- Use bucket lifecycle rules on scratch/checkpoint prefixes (e.g., auto-delete temporary artifacts after 30 days).

## 4. Running Jobs

### Vertex AI CustomJob (GPU Training / Model Evaluation)

- Default to `n1-standard-8` + `NVIDIA_L4` or `a2-highgpu-1g` (`A100-40GB`) with spot/preemptible provisioning when checkpointing is enabled via `CheckpointManager`.
- Pass `--seed`, `--card-id`, `--execution-track`, and `--evidence-timing` to `infra/colab/launch.py` inside the container entrypoint so every Vertex job emits the exact same `run_manifest.json` schema as Colab Ultra.
- Write checkpoints to GCS or mounted storage on an interval shorter than preemption windows.

### GCP Batch (Multi-Seed CPU / Simulator Sweeps)

- Use GCP Batch array jobs for Phase 3–6 mechanistic simulator parameter sweeps and sensitivity audits.
- Pin container images by digest (`@sha256:...`), set `--max-run-duration` on every task spec, and aggregate per-task `run_manifest.json` outputs.

## 5. Teardown Checklist

After every Vertex AI endpoint or Batch sweep completes:

1. Undeploy and delete any online Vertex AI endpoints immediately after scoring (`Track B` runs must lock SHA-256 prediction digests before unblinding).
2. Confirm zero idle GPU VMs or unattached persistent disks remain in Compute Engine.
3. Archive the signed `run_manifest.json` (with `execution_track`, `evidence_timing`, `git_sha`, and output `sha256` digests) into the run record, and verify `python3 -I infra/colab/launch.py scan-secrets <output_dir>` passes.
