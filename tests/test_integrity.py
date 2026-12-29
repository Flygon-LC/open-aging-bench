"""Tests for the Flygon Labs research integrity policy and manifest checker.

Run: python3 -I -m unittest tests.test_integrity -v
"""
import copy
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

from tools import check_integrity as ci

ROOT = ci.ROOT


def _valid_record():
    return {
        "sources": ["casella2019-senescence"],
        "evidence_class": {
            "execution_track": "track_a_offline",
            "evidence_timing": "retrospective",
        },
        "data_rights": {
            "access": "allowed",
            "processing": "allowed",
            "redistribution": "allowed",
            "training": "allowed",
            "derivative_weights": "allowed",
            "hosted_inference": "allowed",
            "public_outputs": "allowed",
            "license_summary": "NCBI GEO public domain / CC0 symbols",
        },
        "privacy": {
            "identifiable_human_data": False,
            "dua_restricted": False,
            "held_out_isolated": True,
        },
        "biosecurity": {
            "pathogen_toxin_dual_use": False,
            "medical_advice_claims": False,
            "reviewed": True,
        },
        "release_approval": {
            "approver": "aribradshaw",
            "status": "approved",
        },
    }


class IntegrityPolicyTests(unittest.TestCase):
    def test_live_repository_passes_integrity_check(self):
        self.assertEqual(ci.validate_repo(ROOT), [])

    def test_policy_doc_requires_version_and_all_sections(self):
        text = (ROOT / "governance" / "INTEGRITY.md").read_text(encoding="utf-8")
        self.assertEqual(ci.validate_policy_doc(text), [])
        self.assertTrue(ci.validate_policy_doc(text.replace("Version: `1.0.0`", "Version: draft")))
        for section in ci.REQUIRED_POLICY_SECTIONS:
            with self.subTest(missing=section):
                errs = ci.validate_policy_doc(text.replace(f"## {section}", "## Other"))
                self.assertTrue(any(section in e for e in errs))

    def test_public_task_transition_without_data_rights_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp)
            shutil.copytree(ROOT / "governance", repo / "governance")
            shutil.copytree(ROOT / "data", repo / "data")
            (repo / "tasks" / "new-open-task").mkdir(parents=True)
            (repo / "tasks" / "new-open-task" / "task.json").write_text(
                json.dumps(
                    {
                        "id": "new-open-task",
                        "kind": "backtest",
                        "status": "open",
                        "opened": "2026-12-14",
                        "data": "casella2019-senescence",
                    }
                ),
                encoding="utf-8",
            )
            errs = ci.validate_repo(repo)
            self.assertTrue(any("new-open-task" in e for e in errs))

    def test_data_rights_requires_all_seven_fields_and_public_redistribution(self):
        rec = _valid_record()
        for field in ci.RIGHTS_FIELDS:
            with self.subTest(omitted=field):
                bad = copy.deepcopy(rec)
                del bad["data_rights"][field]
                errs = ci.validate_governance_record(bad, require_public_redistributable=True)
                self.assertTrue(any(field in e for e in errs))

        for bad_val in ("prohibited", "unknown"):
            with self.subTest(redistribution=bad_val):
                bad = copy.deepcopy(rec)
                bad["data_rights"]["redistribution"] = bad_val
                errs = ci.validate_governance_record(bad, require_public_redistributable=True)
                self.assertTrue(any("redistribution" in e for e in errs))

    def test_evidence_class_rejects_collapsed_fields_and_timing_mismatch(self):
        rec = _valid_record()
        bad_collapsed = copy.deepcopy(rec)
        bad_collapsed["evidence_class"]["badge"] = "track_a_prospective"
        self.assertTrue(ci.validate_governance_record(bad_collapsed))

        bad_missing_axis = copy.deepcopy(rec)
        del bad_missing_axis["evidence_class"]["execution_track"]
        self.assertTrue(ci.validate_governance_record(bad_missing_axis))

        errs = ci.validate_evidence_class(
            {"execution_track": "track_a_offline", "evidence_timing": "prospective"},
            expected_timing="retrospective",
        )
        self.assertTrue(any("evidence_timing" in e for e in errs))

    def test_contamination_unknown_cannot_claim_zero_shot_or_uncontaminated(self):
        for flag in ("claimed_zero_shot", "claimed_uncontaminated"):
            with self.subTest(flag=flag):
                errs = ci.validate_contamination(
                    [
                        {
                            "model": "example-bio-model",
                            "version": "1.0",
                            "split": "held-out-test",
                            "status": "unknown",
                            flag: True,
                        }
                    ]
                )
                self.assertTrue(errs)

        self.assertEqual(
            ci.validate_contamination(
                [
                    {
                        "model": "example-bio-model",
                        "version": "1.0",
                        "split": "held-out-test",
                        "status": "verified-disjoint",
                        "claimed_zero_shot": True,
                        "claimed_uncontaminated": True,
                    }
                ]
            ),
            [],
        )

    def test_missing_or_violated_privacy_biosecurity_approval_is_rejected(self):
        for pillar in ("privacy", "biosecurity", "release_approval"):
            with self.subTest(missing_pillar=pillar):
                bad = _valid_record()
                del bad[pillar]
                errs = ci.validate_governance_record(bad)
                self.assertTrue(any(pillar in e for e in errs))

        bad_bio = _valid_record()
        bad_bio["biosecurity"]["pathogen_toxin_dual_use"] = True
        self.assertTrue(ci.validate_governance_record(bad_bio))

        bad_med = _valid_record()
        bad_med["biosecurity"]["medical_advice_claims"] = True
        self.assertTrue(ci.validate_governance_record(bad_med))

    def test_cli_manifest_mode_accepts_valid_and_rejects_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "manifest.json"
            good = _valid_record()
            good["public_task"] = True
            p.write_text(json.dumps(good), encoding="utf-8")
            ok_proc = subprocess.run(
                [sys.executable, "-I", str(ROOT / "tools" / "check_integrity.py"), "--manifest", str(p)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stderr)

            bad = copy.deepcopy(good)
            del bad["release_approval"]
            p.write_text(json.dumps(bad), encoding="utf-8")
            bad_proc = subprocess.run(
                [sys.executable, "-I", str(ROOT / "tools" / "check_integrity.py"), "--manifest", str(p)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_proc.returncode, 0)
            self.assertIn("release_approval", bad_proc.stderr)


if __name__ == "__main__":
    unittest.main()
