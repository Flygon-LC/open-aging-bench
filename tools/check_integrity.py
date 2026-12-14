#!/usr/bin/env python3
"""Verify Flygon Labs research integrity policy and task/manifest compliance.

Usage:
    python3 -I tools/check_integrity.py
    python3 -I tools/check_integrity.py --manifest path/to/manifest.json
"""
import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

REQUIRED_POLICY_SECTIONS = (
    "Scope and Inheritance",
    "Evidence Class",
    "Data-Use Rights and Contamination",
    "Privacy and Restricted Cohorts",
    "Biosecurity and Medical-Advice Ban",
    "Release Approval",
)
EXECUTION_TRACKS = {"track_a_offline", "track_b_hosted"}
EVIDENCE_TIMINGS = {"retrospective", "prospective"}
COLLAPSED_EVIDENCE_KEYS = {"badge", "class", "evidence_class", "combined", "track_timing"}

RIGHTS_FIELDS = (
    "access",
    "processing",
    "redistribution",
    "training",
    "derivative_weights",
    "hosted_inference",
    "public_outputs",
)
RIGHTS_VALUES = {"allowed", "restricted", "prohibited", "not_applicable", "unknown"}
PUBLIC_TASK_REQUIRED_RIGHTS = ("access", "processing", "redistribution", "public_outputs")

CONTAMINATION_VALUES = {"verified-disjoint", "known-overlap", "unknown", "ineligible"}
DISQUALIFYING_CONTAMINATION = {"unknown", "known-overlap", "ineligible"}
APPROVAL_STATUSES = {"approved", "approved_prior_to_policy"}


def _sources_of(task_obj):
    d = task_obj.get("data")
    if isinstance(d, str):
        return [d]
    if isinstance(d, list):
        return list(d)
    return []


def validate_policy_doc(text):
    """Validate that governance/INTEGRITY.md defines version, required sections, and core invariants."""
    errors = []
    if not isinstance(text, str) or not text.strip():
        return ["governance/INTEGRITY.md is empty"]
    if not re.search(r"Version:\s*`?\d+\.\d+\.\d+`?", text):
        errors.append("governance/INTEGRITY.md missing semantic Version: header")
    headings = set(re.findall(r"^##\s+(.+?)\s*$", text, flags=re.MULTILINE))
    for section in REQUIRED_POLICY_SECTIONS:
        if section not in headings:
            errors.append(f"governance/INTEGRITY.md missing required section: '## {section}'")
    lowered = text.lower()
    if "a hash is not a timestamp" not in lowered:
        errors.append("governance/INTEGRITY.md must explicitly state that a hash is not a timestamp")
    if "medical advice" not in lowered:
        errors.append("governance/INTEGRITY.md must explicitly forbid medical advice claims")
    if "dual-use" not in lowered or "pathogen" not in lowered:
        errors.append("governance/INTEGRITY.md must explicitly prohibit pathogen and dual-use work")
    return errors


def validate_evidence_class(ec, *, expected_timing=None, prefix="evidence_class"):
    """Validate the two-axis evidence_class object without collapsed badges."""
    if not isinstance(ec, dict):
        return [f"{prefix}: must be a JSON object with execution_track and evidence_timing"]
    errors = []
    for bad in sorted(COLLAPSED_EVIDENCE_KEYS & ec.keys()):
        errors.append(f"{prefix}: collapsed field {bad!r} is not allowed; keep execution_track and evidence_timing separate")
    track = ec.get("execution_track")
    timing = ec.get("evidence_timing")
    if track not in EXECUTION_TRACKS:
        errors.append(f"{prefix}.execution_track: must be one of {sorted(EXECUTION_TRACKS)} (got {track!r})")
    if timing not in EVIDENCE_TIMINGS:
        errors.append(f"{prefix}.evidence_timing: must be one of {sorted(EVIDENCE_TIMINGS)} (got {timing!r})")
    if expected_timing is not None and timing != expected_timing:
        errors.append(f"{prefix}.evidence_timing: expected {expected_timing!r} for task kind, got {timing!r}")
    return errors


def validate_data_rights(dr, *, require_public_redistributable=False, prefix="data_rights"):
    """Validate all seven separate data-use right fields and license summary."""
    if not isinstance(dr, dict):
        return [f"{prefix}: must be a JSON object"]
    errors = []
    for field in RIGHTS_FIELDS:
        val = dr.get(field)
        if val not in RIGHTS_VALUES:
            errors.append(f"{prefix}.{field}: must be one of {sorted(RIGHTS_VALUES)} (got {val!r})")
        elif require_public_redistributable and field in PUBLIC_TASK_REQUIRED_RIGHTS and val != "allowed":
            errors.append(f"{prefix}.{field}: open public task requires 'allowed' (got {val!r})")
    summary = dr.get("license_summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append(f"{prefix}.license_summary: must be a non-empty string")
    return errors


def validate_contamination(entries, *, prefix="contamination"):
    """Validate model-split contamination audit entries and zero-shot claim rules."""
    if not isinstance(entries, list):
        return [f"{prefix}: must be a list of model-split audit records"]
    errors = []
    for idx, entry in enumerate(entries):
        loc = f"{prefix}[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{loc}: must be an object")
            continue
        for key in ("model", "version", "split"):
            val = entry.get(key)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{loc}.{key}: must be a non-empty string")
        status = entry.get("status")
        if status not in CONTAMINATION_VALUES:
            errors.append(f"{loc}.status: must be one of {sorted(CONTAMINATION_VALUES)} (got {status!r})")
        elif status in DISQUALIFYING_CONTAMINATION:
            if entry.get("claimed_uncontaminated"):
                errors.append(f"{loc}: status {status!r} cannot be labeled uncontaminated")
            if entry.get("claimed_zero_shot"):
                errors.append(f"{loc}: status {status!r} cannot be used for zero-shot claims")
    return errors


def validate_governance_record(record, *, require_public_redistributable=False, expected_timing=None, prefix="governance"):
    """Validate all five governance pillars (and optional contamination records) on a task or manifest."""
    if not isinstance(record, dict):
        return [f"{prefix}: must be a JSON object"]
    errors = []
    errors.extend(
        validate_evidence_class(
            record.get("evidence_class"),
            expected_timing=expected_timing,
            prefix=f"{prefix}.evidence_class",
        )
    )
    errors.extend(
        validate_data_rights(
            record.get("data_rights"),
            require_public_redistributable=require_public_redistributable,
            prefix=f"{prefix}.data_rights",
        )
    )

    privacy = record.get("privacy")
    if not isinstance(privacy, dict):
        errors.append(f"{prefix}.privacy: missing privacy object")
    else:
        if privacy.get("identifiable_human_data") is not False:
            errors.append(f"{prefix}.privacy.identifiable_human_data: must be false")
        if not isinstance(privacy.get("dua_restricted"), bool):
            errors.append(f"{prefix}.privacy.dua_restricted: must be a boolean")
        elif require_public_redistributable and privacy.get("dua_restricted") is not False:
            errors.append(f"{prefix}.privacy.dua_restricted: open public task must have dua_restricted=false")
        if privacy.get("held_out_isolated") is not True:
            errors.append(f"{prefix}.privacy.held_out_isolated: must be true")

    biosecurity = record.get("biosecurity")
    if not isinstance(biosecurity, dict):
        errors.append(f"{prefix}.biosecurity: missing biosecurity object")
    else:
        if biosecurity.get("pathogen_toxin_dual_use") is not False:
            errors.append(f"{prefix}.biosecurity.pathogen_toxin_dual_use: must be false")
        if biosecurity.get("medical_advice_claims") is not False:
            errors.append(f"{prefix}.biosecurity.medical_advice_claims: must be false")
        if biosecurity.get("reviewed") is not True:
            errors.append(f"{prefix}.biosecurity.reviewed: must be true")

    approval = record.get("release_approval")
    if not isinstance(approval, dict):
        errors.append(f"{prefix}.release_approval: missing release_approval object")
    else:
        approver = approval.get("approver")
        if not isinstance(approver, str) or not approver.strip():
            errors.append(f"{prefix}.release_approval.approver: must be a non-empty string")
        status = approval.get("status")
        if status not in APPROVAL_STATUSES:
            errors.append(f"{prefix}.release_approval.status: must be one of {sorted(APPROVAL_STATUSES)} (got {status!r})")

    if "contamination" in record:
        errors.extend(validate_contamination(record["contamination"], prefix=f"{prefix}.contamination"))
    return errors


def _load_json(path, label, errors):
    if not path.is_file():
        errors.append(f"missing {label}: {path}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"cannot parse {label} ({path}): {exc}")
        return None


def validate_repo(root=ROOT):
    """Validate governance policy, task-rights registry, and every open task under root."""
    root = pathlib.Path(root)
    errors = []

    policy_path = root / "governance" / "INTEGRITY.md"
    if not policy_path.is_file():
        errors.append(f"missing policy file: {policy_path}")
    else:
        errors.extend(validate_policy_doc(policy_path.read_text(encoding="utf-8")))

    registry = _load_json(root / "governance" / "task-rights.json", "governance/task-rights.json", errors)
    sources_map = _load_json(root / "data" / "SOURCES.json", "data/SOURCES.json", errors)
    registry_tasks = {}
    if isinstance(registry, dict):
        if not isinstance(registry.get("policy_version"), str) or not registry["policy_version"].strip():
            errors.append("governance/task-rights.json missing policy_version")
        if registry.get("policy_file") != "governance/INTEGRITY.md":
            errors.append("governance/task-rights.json policy_file must equal 'governance/INTEGRITY.md'")
        if isinstance(registry.get("tasks"), dict):
            registry_tasks = registry["tasks"]
        else:
            errors.append("governance/task-rights.json missing 'tasks' object")
    elif registry is not None:
        errors.append("governance/task-rights.json must be a JSON object")

    tasks_dir = root / "tasks"
    if not tasks_dir.is_dir():
        errors.append(f"missing tasks directory: {tasks_dir}")
        return errors

    for task_file in sorted(tasks_dir.glob("*/task.json")):
        task_obj = _load_json(task_file, str(task_file), errors)
        if not isinstance(task_obj, dict):
            continue
        tid = task_obj.get("id") or task_file.parent.name
        if task_obj.get("status") != "open":
            continue
        gov = task_obj.get("governance") if isinstance(task_obj.get("governance"), dict) else registry_tasks.get(tid)
        if gov is None:
            errors.append(f"tasks/{tid}: open task lacks documented governance/data-rights record")
            continue
        expected_timing = "prospective" if task_obj.get("kind") == "prospective" else "retrospective"
        errors.extend(
            validate_governance_record(
                gov,
                require_public_redistributable=True,
                expected_timing=expected_timing,
                prefix=f"tasks/{tid}",
            )
        )
        expected_sources = _sources_of(task_obj)
        if gov.get("sources") != expected_sources:
            errors.append(f"tasks/{tid}.sources: expected {expected_sources!r}, got {gov.get('sources')!r}")
        if isinstance(sources_map, dict):
            for src_id in expected_sources:
                if src_id not in sources_map:
                    errors.append(f"tasks/{tid}: source {src_id!r} not found in data/SOURCES.json")
        if expected_timing == "prospective" and not (task_obj.get("closesRule") or gov.get("commitment_rule")):
            errors.append(f"tasks/{tid}: prospective task must define closesRule or commitment_rule")

    return errors


def validate_manifest_file(path):
    """Validate a standalone card or evaluation governance manifest JSON file."""
    p = pathlib.Path(path)
    errors = []
    data = _load_json(p, "manifest", errors)
    if data is None:
        return errors
    if not isinstance(data, dict):
        return [f"manifest ({p}): top-level JSON must be an object"]
    record = data.get("governance") if isinstance(data.get("governance"), dict) else data
    public_flag = bool(data.get("public_task") or data.get("status") == "open")
    errors.extend(validate_governance_record(record, require_public_redistributable=public_flag))
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify Flygon Labs research integrity compliance.")
    parser.add_argument("--manifest", help="Optional standalone governance manifest JSON file to validate.")
    args = parser.parse_args(argv)

    if args.manifest:
        errors = validate_manifest_file(args.manifest)
        target = args.manifest
    else:
        errors = validate_repo(ROOT)
        target = "repository"

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"ok: {target} passes research integrity checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
