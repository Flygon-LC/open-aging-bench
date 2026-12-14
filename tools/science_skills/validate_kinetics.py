#!/usr/bin/env python3
"""Validate kinetics/constants.json against schema, species/unit rules, and provenance logs.

Usage:
    python3 -I tools/science_skills/validate_kinetics.py
    python3 -I tools/science_skills/validate_kinetics.py --min-count 50
"""
import argparse
import json
import math
import pathlib
import re
import sys

try:
    from tools.science_skills import provenance as prov
except ModuleNotFoundError:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import provenance as prov  # type: ignore

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent

VALID_DOMAINS = {
    "telomere",
    "telomerase",
    "shelterin",
    "dna_polymerase",
    "dna_repair",
    "sasp",
    "gompertz",
    "senescence",
    "mitochondria",
    "proteostasis",
    "ecm",
}
UNCERTAINTY_TYPES = {"ci95", "sd", "sem", "range", "exact", "bounds"}
EXECUTION_TRACKS = {"track_a_offline", "track_b_hosted"}
EVIDENCE_TIMINGS = {"retrospective", "prospective"}

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MIXED_SPECIES_RE = re.compile(r"(/|&|\band\b|\bor\b|\bmixed\b|,|;)", flags=re.IGNORECASE)


def _is_number(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def validate_constant_entry(entry, prov_dir, *, index=0):
    """Validate one entry in kinetics/constants.json."""
    if not isinstance(entry, dict):
        return [f"constants[{index}]: must be an object"]
    cid = entry.get("id") or f"index_{index}"
    loc = f"constants[{cid}]"
    errors = []

    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{2,80}", str(entry.get("id", ""))):
        errors.append(f"{loc}.id: invalid identifier {entry.get('id')!r}")
    if not isinstance(entry.get("name"), str) or len(entry["name"].strip()) < 3:
        errors.append(f"{loc}.name: must be at least 3 characters")
    if entry.get("domain") not in VALID_DOMAINS:
        errors.append(f"{loc}.domain: must be one of {sorted(VALID_DOMAINS)} (got {entry.get('domain')!r})")
    if not _is_number(entry.get("value")):
        errors.append(f"{loc}.value: must be a finite number (got {entry.get('value')!r})")

    unit = entry.get("unit")
    if not isinstance(unit, str) or not unit.strip():
        errors.append(f"{loc}.unit: must be a non-empty string")

    unc = entry.get("uncertainty")
    if not isinstance(unc, dict):
        errors.append(f"{loc}.uncertainty: must be a JSON object")
    else:
        if unc.get("type") not in UNCERTAINTY_TYPES:
            errors.append(f"{loc}.uncertainty.type: must be one of {sorted(UNCERTAINTY_TYPES)}")
        for bound in ("low", "high", "sd"):
            val = unc.get(bound)
            if val is not None and not _is_number(val):
                errors.append(f"{loc}.uncertainty.{bound}: must be finite number or null")
        if unc.get("low") is not None and unc.get("high") is not None and unc["low"] > unc["high"]:
            errors.append(f"{loc}.uncertainty: low ({unc['low']}) exceeds high ({unc['high']})")
        if not isinstance(unc.get("notes"), str):
            errors.append(f"{loc}.uncertainty.notes: must be a string")

    org = entry.get("organism")
    if not isinstance(org, str) or len(org.strip()) < 3:
        errors.append(f"{loc}.organism: must be a single species name")
    elif MIXED_SPECIES_RE.search(org):
        errors.append(f"{loc}.organism: mixed species not allowed ({org!r}); split into separate constants")

    for req_str in ("cell_type", "assay_method", "source_ref"):
        val = entry.get(req_str)
        if not isinstance(val, str) or len(val.strip()) < 2:
            errors.append(f"{loc}.{req_str}: must be a non-empty string")

    doi = str(entry.get("doi", "")).strip()
    if not (DOI_RE.match(doi) or doi.startswith("https://")):
        errors.append(f"{loc}.doi: must be a valid DOI (10.xxxx/...) or primary https:// URL (got {doi!r})")

    dv = str(entry.get("date_verified", ""))
    if not DATE_RE.match(dv):
        errors.append(f"{loc}.date_verified: must be YYYY-MM-DD (got {dv!r})")

    ec = entry.get("evidence_class")
    if not isinstance(ec, dict):
        errors.append(f"{loc}.evidence_class: must be an object with execution_track and evidence_timing")
    else:
        if ec.get("execution_track") not in EXECUTION_TRACKS:
            errors.append(f"{loc}.evidence_class.execution_track: invalid {ec.get('execution_track')!r}")
        if ec.get("evidence_timing") not in EVIDENCE_TIMINGS:
            errors.append(f"{loc}.evidence_class.evidence_timing: invalid {ec.get('evidence_timing')!r}")

    plog_id = str(entry.get("provenance_log_id", ""))
    if not plog_id:
        errors.append(f"{loc}.provenance_log_id: missing")
    else:
        log_path = pathlib.Path(prov_dir) / f"{plog_id}.json"
        errors.extend(prov.verify_provenance_log(log_path))

    return errors


def validate_kinetics(constants_path, provenance_dir, *, min_count=0):
    """Validate kinetics/constants.json and all referenced provenance logs."""
    cpath = pathlib.Path(constants_path)
    pdir = pathlib.Path(provenance_dir)
    if not cpath.is_file():
        return [f"missing constants file: {cpath}"]
    try:
        doc = json.loads(cpath.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{cpath}: invalid JSON ({exc})"]
    if not isinstance(doc, dict):
        return [f"{cpath}: top-level JSON must be an object"]

    errors = []
    if doc.get("schema_version") != "1.0.0":
        errors.append(f"schema_version must be '1.0.0' (got {doc.get('schema_version')!r})")
    if doc.get("policy_ref") != "governance/INTEGRITY.md":
        errors.append(f"policy_ref must be 'governance/INTEGRITY.md' (got {doc.get('policy_ref')!r})")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", str(doc.get("updated_utc", ""))):
        errors.append("updated_utc must be ISO-8601 UTC timestamp YYYY-MM-DDTHH:MM:SSZ")

    constants = doc.get("constants")
    if not isinstance(constants, list):
        errors.append("constants must be a JSON array")
        return errors

    if len(constants) < min_count:
        errors.append(f"constants count {len(constants)} is below required minimum {min_count}")

    seen_ids = set()
    for idx, entry in enumerate(constants):
        if isinstance(entry, dict) and entry.get("id"):
            cid = entry["id"]
            if cid in seen_ids:
                errors.append(f"duplicate constant id: {cid!r}")
            seen_ids.add(cid)
        errors.extend(validate_constant_entry(entry, pdir, index=idx))

    if pdir.is_dir():
        for log_file in sorted(pdir.glob("*.json")):
            errors.extend(prov.verify_provenance_log(log_file))

    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate Flygon Labs kinetic parameter registry.")
    parser.add_argument("--file", default=str(ROOT / "kinetics" / "constants.json"))
    parser.add_argument("--provenance-dir", default=str(ROOT / "kinetics" / "provenance"))
    parser.add_argument("--min-count", type=int, default=0)
    args = parser.parse_args(argv)

    errors = validate_kinetics(args.file, args.provenance_dir, min_count=args.min_count)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    doc = json.loads(pathlib.Path(args.file).read_text(encoding="utf-8"))
    print(f"ok: {len(doc['constants'])} verified constant(s) in {args.file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
