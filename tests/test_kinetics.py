"""Tests for the Flygon Labs kinetic parameter extraction pipeline and provenance logger.

Run: python3 -I -m unittest tests.test_kinetics -v
"""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from tools.science_skills import provenance as prov
from tools.science_skills import validate_kinetics as vk

ROOT = vk.ROOT


def _sample_constant(log_id="uniprot_o14746"):
    return {
        "id": "sample_kinetic_rate",
        "name": "Sample kinetic rate constant",
        "domain": "telomerase",
        "value": 1.25,
        "unit": "s^-1",
        "uncertainty": {
            "type": "sd",
            "low": 1.1,
            "high": 1.4,
            "sd": 0.15,
            "notes": "Synthetic test entry",
        },
        "organism": "Homo sapiens",
        "cell_type": "purified recombinant enzyme",
        "assay_method": "stopped-flow kinetics",
        "doi": "10.1093/nar/gkr665",
        "source_ref": "Table 1",
        "date_verified": "2026-12-14",
        "provenance_log_id": log_id,
        "evidence_class": {
            "execution_track": "track_a_offline",
            "evidence_timing": "retrospective",
        },
    }


class KineticsPipelineTests(unittest.TestCase):
    def test_live_kinetics_and_provenance_logs_are_valid(self):
        cpath = ROOT / "kinetics" / "constants.json"
        pdir = ROOT / "kinetics" / "provenance"
        self.assertEqual(vk.validate_kinetics(cpath, pdir), [])
        doc = json.loads(cpath.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(doc["constants"]), 14)

    def test_provenance_url_builder_and_offline_fetch_and_tamper_detection(self):
        self.assertEqual(prov.build_url("uniprot", "O14746"), "https://rest.uniprot.org/uniprotkb/O14746.json")
        self.assertIn("db=pubmed", prov.build_url("pubmed", "21852327", mode="xml"))
        self.assertIn("id=PMC3241663", prov.build_url("pmc", "3241663"))
        self.assertIn("compound/cid/5743", prov.build_url("pubchem", "5743"))
        self.assertIn("db=clinvar", prov.build_url("clinvar", "12345"))
        self.assertEqual(prov.build_url("alphafold", "O14746"), "https://alphafold.ebi.ac.uk/api/prediction/O14746")

        payload_bytes = json.dumps(
            {
                "primaryAccession": "O14746",
                "uniProtkbId": "TERT_HUMAN",
                "organism": {"scientificName": "Homo sapiens", "taxonId": 9606},
                "genes": [{"geneName": {"value": "TERT"}}],
                "sequence": {"length": 1132, "molWeight": 126997, "crc64": "ABCDEF"},
            }
        ).encode("utf-8")

        def mock_fetcher(_url):
            return 200, payload_bytes

        with tempfile.TemporaryDirectory() as tmp:
            pdir = pathlib.Path(tmp)
            log = prov.fetch_and_log(
                "uniprot",
                "O14746",
                pdir,
                fetcher=mock_fetcher,
                retrieved_utc="2026-12-14T00:00:00Z",
            )
            log_file = pdir / f"{log['log_id']}.json"
            self.assertEqual(prov.verify_provenance_log(log_file), [])
            self.assertEqual(log["summary"]["sequenceLength_aa"], 1132)

            # Tampering with a provenance log field must break log_sha256 verification.
            tampered = json.loads(log_file.read_text(encoding="utf-8"))
            tampered["summary"]["sequenceLength_aa"] = 9999
            log_file.write_text(json.dumps(tampered), encoding="utf-8")
            errs = prov.verify_provenance_log(log_file)
            self.assertTrue(any("log_sha256 mismatch" in e for e in errs))

    def test_validator_rejects_bad_entries_and_min_count(self):
        pdir = ROOT / "kinetics" / "provenance"

        def write_and_validate(entries, *, min_count=0, prov_dir=pdir):
            with tempfile.TemporaryDirectory() as tmp:
                cfile = pathlib.Path(tmp) / "constants.json"
                cfile.write_text(
                    json.dumps(
                        {
                            "schema_version": "1.0.0",
                            "updated_utc": "2026-12-14T00:00:00Z",
                            "policy_ref": "governance/INTEGRITY.md",
                            "constants": entries,
                        }
                    ),
                    encoding="utf-8",
                )
                return vk.validate_kinetics(cfile, prov_dir, min_count=min_count)

        base = _sample_constant()
        self.assertEqual(write_and_validate([base]), [])
        self.assertTrue(any("below required minimum" in e for e in write_and_validate([base], min_count=50)))

        bad_cases = [
            ("missing_doi", lambda e: e.update(doi="")),
            ("bad_doi", lambda e: e.update(doi="not-a-doi")),
            ("empty_unit", lambda e: e.update(unit="  ")),
            ("mixed_species_slash", lambda e: e.update(organism="Homo sapiens / Mus musculus")),
            ("mixed_species_and", lambda e: e.update(organism="mouse and human")),
            ("empty_cell_type", lambda e: e.update(cell_type="")),
            ("missing_uncertainty", lambda e: e.pop("uncertainty")),
            ("bad_date", lambda e: e.update(date_verified="Dec 14, 2026")),
            ("dangling_provenance", lambda e: e.update(provenance_log_id="missing_log_xyz")),
            ("bad_evidence_class", lambda e: e["evidence_class"].update(execution_track="combined")),
        ]
        for label, mutate in bad_cases:
            with self.subTest(case=label):
                bad = copy.deepcopy(base)
                mutate(bad)
                self.assertTrue(write_and_validate([bad]), label)

    def test_cli_validator_and_provenance_commands(self):
        ok_val = subprocess.run(
            [sys.executable, "-I", str(ROOT / "tools" / "science_skills" / "validate_kinetics.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(ok_val.returncode, 0, ok_val.stderr)

        fail_min = subprocess.run(
            [sys.executable, "-I", str(ROOT / "tools" / "science_skills" / "validate_kinetics.py"), "--min-count", "50"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(fail_min.returncode, 0)

        ok_prov = subprocess.run(
            [sys.executable, "-I", str(ROOT / "tools" / "science_skills" / "provenance.py"), "verify"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(ok_prov.returncode, 0, ok_prov.stderr)


if __name__ == "__main__":
    unittest.main()
