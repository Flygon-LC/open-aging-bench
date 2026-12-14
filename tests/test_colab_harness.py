"""Tests for the Flygon Labs Colab Ultra compute harness.

Run: python3 -I -m unittest tests.test_colab_harness -v
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from infra.colab import manifest as mf

ROOT = pathlib.Path(__file__).resolve().parent.parent


class ColabHarnessTests(unittest.TestCase):
    def test_bootstrap_notebook_is_valid_nbformat_with_no_outputs_or_secrets(self):
        nb_path = ROOT / "infra" / "colab" / "bootstrap.ipynb"
        nb = json.loads(nb_path.read_text(encoding="utf-8"))
        self.assertEqual(nb.get("nbformat"), 4)
        self.assertTrue(nb.get("cells"))
        for cell in nb["cells"]:
            if cell.get("cell_type") == "code":
                self.assertEqual(cell.get("outputs"), [])
                self.assertIsNone(cell.get("execution_count"))
        self.assertEqual(mf.scan_tree_for_secrets([ROOT / "infra" / "colab", ROOT / "infra" / "gcp"]), [])

    def test_budget_and_restricted_accelerator_guardrails(self):
        self.assertEqual(mf.validate_budget_and_accelerator("L4", 10.0, 20.0), [])
        self.assertEqual(mf.validate_budget_and_accelerator("A100-40GB", 50.0, 100.0), [])

        for acc in ("H100", "G4", "TPU"):
            with self.subTest(restricted=acc):
                errs = mf.validate_budget_and_accelerator(acc, 5.0, 0.0)
                self.assertTrue(any("written exception" in e for e in errs))
                ok = mf.validate_budget_and_accelerator(
                    acc,
                    5.0,
                    0.0,
                    written_exception={"reason": "Phase 4 CellGemma VRAM", "approved_by": "aribradshaw"},
                )
                self.assertEqual(ok, [])

        over = mf.validate_budget_and_accelerator("L4", 150.0, 900.0, ceiling=1000.0)
        self.assertTrue(any("ceiling exceeded" in e for e in over))

    def test_secret_scanner_detects_synthetic_tokens_and_passes_clean_text(self):
        fake_tokens = [
            "hf_" + "A1b2C3d4E5f6G7h8",
            "AI" + "za" + "SyDummyKey12345678901234567",
            "gh" + "o_" + "1234567890abcdefghij1234567890",
            "flow" + "_" + "abc123def456ghi789",
            "-----BEGIN " + "PRIVATE KEY-----",
        ]
        for tok in fake_tokens:
            with self.subTest(token=tok[:8]):
                self.assertTrue(mf.scan_for_secrets(f"leaked={tok}"))

        self.assertEqual(mf.scan_for_secrets('{"card_id":"15328","seed":42}'), [])

    def test_checkpoint_manager_save_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            mgr = mf.CheckpointManager(pathlib.Path(tmp) / "ckpt")
            self.assertIsNone(mgr.load())
            mgr.save(step=2, seed=42, elapsed_seconds=1.5, preemption_count=1, metadata={"digest": "abc"})
            loaded = mgr.load()
            self.assertEqual(loaded["step"], 2)
            self.assertEqual(loaded["preemption_count"], 1)
            self.assertEqual(loaded["metadata"]["digest"], "abc")

    def test_launch_cli_smoke_with_preemption_resume_and_manifest_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "run_out"
            launch = str(ROOT / "infra" / "colab" / "launch.py")

            # First invocation simulates preemption after step 2.
            p1 = subprocess.run(
                [
                    sys.executable, "-I", launch, "run",
                    "--card-id", "15328",
                    "--accelerator", "L4",
                    "--seed", "42",
                    "--estimated-cu", "2.0",
                    "--month-cu-spent", "10.0",
                    "--output-dir", str(out_dir),
                    "--smoke-steps", "3",
                    "--simulate-preempt-after", "2",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p1.returncode, 0, p1.stderr)
            m1 = json.loads((out_dir / "run_manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(m1["preempted"])
            self.assertEqual(m1["checkpoint_count"], 2)

            # Second invocation resumes from step 2 and completes step 3.
            p2 = subprocess.run(
                [
                    sys.executable, "-I", launch, "run",
                    "--card-id", "15328",
                    "--accelerator", "L4",
                    "--seed", "42",
                    "--estimated-cu", "2.0",
                    "--month-cu-spent", "10.0",
                    "--output-dir", str(out_dir),
                    "--smoke-steps", "3",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p2.returncode, 0, p2.stderr)
            manifest_path = out_dir / "run_manifest.json"
            m2 = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertTrue(m2["preempted"])
            self.assertTrue(m2["checkpoint_resumed"])
            self.assertEqual(m2["checkpoint_count"], 3)
            self.assertEqual(m2["evidence_class"], {"execution_track": "track_a_offline", "evidence_timing": "retrospective"})
            self.assertIn("smoke_result.json", m2["outputs"])
            self.assertEqual(
                m2["outputs"]["smoke_result.json"],
                mf.sha256_file(out_dir / "smoke_result.json"),
            )

            p_val = subprocess.run(
                [sys.executable, "-I", launch, "validate-manifest", str(manifest_path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(p_val.returncode, 0, p_val.stderr)

            # Restricted accelerator without written exception must fail closed.
            p_bad = subprocess.run(
                [
                    sys.executable, "-I", launch, "run",
                    "--accelerator", "H100",
                    "--output-dir", str(out_dir),
                    "--smoke-steps", "1",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(p_bad.returncode, 0)
            self.assertIn("written exception", p_bad.stderr)


if __name__ == "__main__":
    unittest.main()
