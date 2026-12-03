import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone

from molecular import evaluate as e


class Molecular(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        for name, contents in {
            "train-x.csv": "id,x\na,1\nb,2\n",
            "test-x.csv": "id,x\nc,3\n",
            "train-y.csv": "id,A,B,C\na,1,0,2\nb,2,0,4\n",
            "truth.csv": "id,C,B,A\nc,6,0,3\n",
            "round.json": json.dumps(dict(study="demo", outcome_source="fixture", preprocessing="v1",
                                          model_cutoff="2025-01-01", closes="2026-01-01T00:00:00Z")),
        }.items():
            (self.path / name).write_text(contents)

    def test_response_scores_align_genes(self):
        for track in e.TRACKS[:3]:
            x, y, query = e.inputs(self.path, track)
            for method in ("average", "linear"):
                pred = e.baseline(track, method, x, y, query)
                self.assertAlmostEqual(e.score(track, pred, e.matrix(self.path / "truth.csv"))["mean_pearson_delta"], 1)
            with self.assertRaises(ValueError):
                e.score(track, pred, pred.rename(index={"c": "other"}))

    def test_invalid_inputs(self):
        for bad in ("id,x,x\nc,1,2", "id,x\nc,nan", "id,x\na,2", "id,x\nc,1\nc,3"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                (self.path / "test-x.csv").write_text(bad)
                e.inputs(self.path, "prospective")

    def test_freeze_then_reveal(self):
        from io import StringIO
        from contextlib import redirect_stdout, redirect_stderr
        base = ["evaluate", "prospective", str(self.path)]
        prediction = str(self.path / "truth.csv")
        with patch("molecular.evaluate.datetime", wraps=datetime) as clock, redirect_stderr(StringIO()):
            clock.now.return_value = datetime(2025, 1, 1, tzinfo=timezone.utc)
            with patch("sys.argv", base + ["freeze", prediction, "--method", "v1"]), redirect_stdout(StringIO()) as out:
                e.main()
                digest = json.loads(out.getvalue())["sha256"]
            args = base + ["score", prediction, prediction, "--method", "v1", "--digest", digest]
            with patch("sys.argv", args), self.assertRaises(SystemExit):
                e.main()
            clock.now.return_value = datetime(2026, 1, 2, tzinfo=timezone.utc)
            with patch("sys.argv", args), redirect_stdout(StringIO()) as out:
                e.main()
                self.assertAlmostEqual(json.loads(out.getvalue())["mean_pearson_delta"], 1)
            (self.path / "test-x.csv").write_text("id,x\nc,4\n")
            with patch("sys.argv", args), self.assertRaises(SystemExit):
                e.main()
