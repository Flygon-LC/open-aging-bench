"""Run manifest schema, budget/accelerator guardrails, secret scanner, and checkpointing for Colab Ultra."""
import datetime as _dt
import hashlib
import json
import os
import pathlib
import re
import subprocess
import uuid

RESTRICTED_ACCELERATORS = {"H100", "G4", "TPU"}
ALLOWED_ACCELERATORS = {"CPU", "T4", "L4", "A100-40GB", "A100-80GB", "H100", "G4", "TPU"}
DEFAULT_MONTHLY_CU_CEILING = 1000.0

EXECUTION_TRACKS = {"track_a_offline", "track_b_hosted"}
EVIDENCE_TIMINGS = {"retrospective", "prospective"}

CU_RATES_PER_HOUR = {
    "CPU": 0.0,
    "T4": 1.96,
    "L4": 4.82,
    "A100-40GB": 11.77,
    "A100-80GB": 16.5,
    "H100": 25.0,
    "G4": 8.0,
    "TPU": 6.0,
}

# Patterns assembled without literal token prefixes so scanning this file itself never false-positives.
SECRET_PATTERNS = (
    ("huggingface_token", re.compile("hf" + r"_[A-Za-z0-9]{10,}")),
    ("google_api_key", re.compile("AI" + r"za[0-9A-Za-z\-_]{20,}")),
    ("github_token", re.compile("gh" + r"[opusr]_[A-Za-z0-9]{20,}")),
    ("flow_api_key", re.compile("flow" + r"_[A-Za-z0-9_\-]{16,}")),
    ("private_key_pem", re.compile("-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----")),
    (
        "secret_env_assignment",
        re.compile(
            r"\b(?:HF_TOKEN|ALPHA_GENOME_API_KEY|GOOGLE_APPLICATION_CREDENTIALS_JSON)\s*=\s*['\"]?[A-Za-z0-9/+=_\-]{12,}"
        ),
    ),
)

REQUIRED_MANIFEST_FIELDS = (
    "schema_version",
    "run_id",
    "card_id",
    "git_sha",
    "git_dirty",
    "evidence_class",
    "accelerator",
    "cu_rate_per_hour",
    "cu_used",
    "cu_remaining",
    "wall_seconds",
    "seed",
    "preempted",
    "checkpoint_resumed",
    "checkpoint_count",
    "outputs",
    "timestamp_utc",
)


def utc_now_iso():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    """Return lowercase hex SHA-256 digest of a file."""
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_outputs(paths, base_dir=None):
    """Hash a collection of output files into {relative_or_name: sha256}."""
    out = {}
    base = pathlib.Path(base_dir).resolve() if base_dir is not None else None
    for item in sorted(pathlib.Path(p) for p in paths):
        if not item.is_file():
            continue
        resolved = item.resolve()
        if base is not None:
            try:
                key = resolved.relative_to(base).as_posix()
            except ValueError:
                key = item.name
        else:
            key = item.as_posix()
        out[key] = sha256_file(resolved)
    return out


def scan_for_secrets(text):
    """Return descriptions of any secret patterns detected in text."""
    if not text:
        return []
    findings = []
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            findings.append(f"detected potential secret ({label})")
    return findings


def scan_tree_for_secrets(paths):
    """Scan files or directories recursively for leaked token/key patterns."""
    findings = []
    for raw in paths:
        p = pathlib.Path(raw)
        candidates = [p] if p.is_file() else sorted(f for f in p.rglob("*") if f.is_file())
        for f in candidates:
            if ".git" in f.parts or ".venv" in f.parts or "__pycache__" in f.parts:
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except OSError as exc:
                findings.append(f"{f}: unreadable ({exc})")
                continue
            for hit in scan_for_secrets(text):
                findings.append(f"{f}: {hit}")
    return findings


def normalize_accelerator(accelerator):
    return str(accelerator or "").strip().upper()


def validate_budget_and_accelerator(
    accelerator,
    estimated_cu,
    month_cu_spent,
    *,
    ceiling=DEFAULT_MONTHLY_CU_CEILING,
    written_exception=None,
):
    """Enforce monthly CU ceiling and written-exception gate for H100/G4/TPU."""
    errors = []
    acc = normalize_accelerator(accelerator)
    if acc not in ALLOWED_ACCELERATORS:
        errors.append(f"unsupported accelerator {accelerator!r}; allowed: {sorted(ALLOWED_ACCELERATORS)}")
    if estimated_cu < 0:
        errors.append(f"estimated_cu must be non-negative (got {estimated_cu})")
    if month_cu_spent < 0:
        errors.append(f"month_cu_spent must be non-negative (got {month_cu_spent})")
    if ceiling <= 0:
        errors.append(f"monthly ceiling must be positive (got {ceiling})")

    if month_cu_spent + estimated_cu > ceiling:
        errors.append(
            f"monthly CU ceiling exceeded: spent ({month_cu_spent:.2f}) + estimated ({estimated_cu:.2f}) "
            f"> ceiling ({ceiling:.2f})"
        )

    if acc in RESTRICTED_ACCELERATORS:
        if not isinstance(written_exception, dict):
            errors.append(f"accelerator {acc} requires a written exception with 'reason' and 'approved_by'")
        else:
            reason = str(written_exception.get("reason", "")).strip()
            approver = str(written_exception.get("approved_by", "")).strip()
            if not reason or not approver:
                errors.append(f"accelerator {acc} written exception requires non-empty 'reason' and 'approved_by'")
    return errors


def git_info(repo_dir=None):
    """Best-effort current git SHA and dirty state."""
    cwd = str(repo_dir) if repo_dir is not None else None
    try:
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=cwd, text=True, stderr=subprocess.DEVNULL).strip()
        dirty = bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=cwd, text=True, stderr=subprocess.DEVNULL).strip()
        )
        return sha, dirty
    except (OSError, subprocess.CalledProcessError):
        return "unknown", False


def build_manifest(
    *,
    card_id,
    accelerator,
    execution_track,
    evidence_timing,
    seed,
    wall_seconds,
    cu_used,
    cu_remaining,
    outputs,
    git_sha="unknown",
    git_dirty=False,
    preempted=False,
    checkpoint_resumed=False,
    checkpoint_count=0,
    written_exception=None,
    run_id=None,
    timestamp_utc=None,
):
    """Construct a schema-compliant run_manifest dict."""
    acc = normalize_accelerator(accelerator)
    manifest = {
        "schema_version": "1.0.0",
        "run_id": run_id or str(uuid.uuid4()),
        "card_id": str(card_id),
        "git_sha": git_sha,
        "git_dirty": bool(git_dirty),
        "evidence_class": {
            "execution_track": execution_track,
            "evidence_timing": evidence_timing,
        },
        "accelerator": acc,
        "cu_rate_per_hour": CU_RATES_PER_HOUR.get(acc, 0.0),
        "cu_used": round(float(cu_used), 4),
        "cu_remaining": None if cu_remaining is None else round(float(cu_remaining), 4),
        "wall_seconds": round(float(wall_seconds), 4),
        "seed": int(seed),
        "preempted": bool(preempted),
        "checkpoint_resumed": bool(checkpoint_resumed),
        "checkpoint_count": int(checkpoint_count),
        "outputs": dict(outputs),
        "timestamp_utc": timestamp_utc or utc_now_iso(),
    }
    if written_exception is not None:
        manifest["written_exception"] = written_exception
    return manifest


def validate_manifest(manifest):
    """Validate a run_manifest dictionary for schema, budget/exception rules, and zero secrets."""
    if not isinstance(manifest, dict):
        return ["manifest must be a JSON object"]
    errors = []
    for field in REQUIRED_MANIFEST_FIELDS:
        if field not in manifest:
            errors.append(f"manifest missing required field: {field}")

    ec = manifest.get("evidence_class")
    if not isinstance(ec, dict):
        errors.append("evidence_class must be an object with execution_track and evidence_timing")
    else:
        if ec.get("execution_track") not in EXECUTION_TRACKS:
            errors.append(f"invalid execution_track: {ec.get('execution_track')!r}")
        if ec.get("evidence_timing") not in EVIDENCE_TIMINGS:
            errors.append(f"invalid evidence_timing: {ec.get('evidence_timing')!r}")

    acc = normalize_accelerator(manifest.get("accelerator"))
    if acc not in ALLOWED_ACCELERATORS:
        errors.append(f"invalid accelerator: {manifest.get('accelerator')!r}")
    elif acc in RESTRICTED_ACCELERATORS:
        exc = manifest.get("written_exception")
        if not isinstance(exc, dict) or not str(exc.get("reason", "")).strip() or not str(exc.get("approved_by", "")).strip():
            errors.append(f"restricted accelerator {acc} requires written_exception with reason and approved_by")

    outputs = manifest.get("outputs")
    if not isinstance(outputs, dict):
        errors.append("outputs must be a mapping of relative path -> sha256")
    else:
        for rel, digest in outputs.items():
            if not re.fullmatch(r"[0-9a-f]{64}", str(digest or "")):
                errors.append(f"output {rel!r} has invalid sha256 digest: {digest!r}")

    for numeric in ("cu_rate_per_hour", "cu_used", "wall_seconds"):
        val = manifest.get(numeric)
        if not isinstance(val, (int, float)) or isinstance(val, bool) or val < 0:
            errors.append(f"{numeric} must be a non-negative number")

    if isinstance(manifest.get("seed"), bool) or not isinstance(manifest.get("seed"), int):
        errors.append("seed must be an integer")

    for hit in scan_for_secrets(json.dumps(manifest, sort_keys=True)):
        errors.append(f"manifest secret scan failure: {hit}")
    return errors


class CheckpointManager:
    """Atomic checkpoint state persistence for 24-hour preemptible Colab runs."""

    def __init__(self, checkpoint_dir):
        self.dir = pathlib.Path(checkpoint_dir)
        self.state_path = self.dir / "checkpoint_state.json"

    def load(self):
        if not self.state_path.is_file():
            return None
        return json.loads(self.state_path.read_text(encoding="utf-8"))

    def save(self, *, step, seed, elapsed_seconds, preemption_count=0, metadata=None):
        self.dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "step": int(step),
            "seed": int(seed),
            "elapsed_seconds": round(float(elapsed_seconds), 4),
            "preemption_count": int(preemption_count),
            "metadata": dict(metadata or {}),
            "updated_utc": utc_now_iso(),
        }
        tmp = self.dir / "checkpoint_state.json.tmp"
        tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, self.state_path)
        return payload
