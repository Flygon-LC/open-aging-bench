"""Tests for the checker. Run: python3 -I -m unittest discover -s tests -t . -v"""
import json, math, pathlib, shutil, tempfile, unittest

from bench import check, data, lint, prepare, score

ROOT = data.ROOT
GOOD_DOC = '"""' + "A test method: " + "it carries the last observed death rates forward unchanged for every age. " * 4 + '"""\n'


def write(src, name="t.py"):
    d = pathlib.Path(tempfile.mkdtemp())
    p = d / name
    p.write_text(src)
    return p


class Lint(unittest.TestCase):
    def errors(self, body, doc=GOOD_DOC):
        return lint.lint(write(doc + body))["errors"]

    def test_baselines_pass(self):
        for f in (ROOT / "submissions").glob("*/*.py"):
            self.assertEqual(lint.lint(f)["errors"], [], f)

    def test_needs_docstring_and_forecast(self):
        e = lint.lint(write("def forecast(h, n):\n    return {}\n"))["errors"]
        self.assertTrue(any("docstring" in x for x in e))
        self.assertTrue(any("forecast" in x for x in self.errors("def other():\n    pass\n")))

    def test_template_is_not_submittable_as_is(self):
        self.assertFalse(lint.lint(ROOT / "tasks" / "TEMPLATE.py")["ok"])

    def test_blocks_io_and_escape_hatches(self):
        for body in ("import os\n", "import subprocess\n", "from importlib import import_module\n", "import socket\n",
                     "x = open('a')\n", "eval('1')\n", "exec('1')\n", "__import__('os')\n", "getattr(1, 'real')\n",
                     "import numpy as np\nnp.load('x')\n", "import pandas as pd\npd.read_csv('x')\n",
                     "x = (1).__class__\n", "from numpy import load\n", "from . import x\n"):
            with self.subTest(body=body):
                self.assertTrue(self.errors(body + "def forecast(h, n):\n    return {}\n"), body)

    def test_blocks_typed_in_numbers(self):
        table = "T = [" + ", ".join(str(0.001 * i) for i in range(100)) + "]\n"
        self.assertTrue(any("literal" in x for x in self.errors(table + "def forecast(h, n):\n    return {}\n")))
        big = "S = '" + "1.0," * 200 + "'\n"
        self.assertTrue(any("string literal" in x for x in self.errors(big + "def forecast(h, n):\n    return {}\n")))


class Prepare(unittest.TestCase):
    def test_inputs_never_contain_scored_years(self):
        for tid in ("eu-mortality-backtest", "eu-mortality-2025"):
            t = data.task(tid)
            for origin, payload in prepare.inputs(t):
                self.assertEqual(payload["years"][-1], origin)
                self.assertEqual(max(payload["years"]), origin)
                for rows in payload["series"].values():
                    self.assertEqual(len(rows), len(payload["years"]))

    def test_snapshot_hash_is_checked(self):
        src = data.source("eurostat-mx")
        p = ROOT / src["file"]
        saved = p.read_bytes()
        try:
            p.write_bytes(saved + b"x")
            with self.assertRaises(ValueError):
                data.load_mx(data.task("eu-mortality-backtest"))
        finally:
            p.write_bytes(saved)


class Senescent(unittest.TestCase):
    def test_scored_labels_stay_out_of_the_sandbox(self):
        t = data.task("senescent-cells")
        _, payload = prepare.inputs(t)[0]
        self.assertTrue(payload["score"])
        self.assertTrue(all("y" not in row for row in payload["score"]))
        self.assertTrue(all(row["y"] in (0, 1) for row in payload["train"]))
        scored = {row["id"] for row in payload["score"]}
        self.assertTrue(all(data.senolytic_holdout(i) for i in scored))
        self.assertEqual(len(scored), 509)

    def test_perfect_forecast_scores_zero_and_all_zero_scores_one_half(self):
        t = data.task("senescent-cells")
        rows, _, _ = data.load_senolytics(t)
        hold = {r["id"]: r["y"] for r in rows if data.senolytic_holdout(r["id"])}
        perfect = {"origins": {"0": {"forecast": {i: float(y) for i, y in hold.items()}}}}
        zeros = {"origins": {"0": {"forecast": {i: 0.0 for i in hold}}}}
        self.assertEqual(score.score(t, perfect)["score"], 0)
        self.assertEqual(score.score(t, zeros)["score"], 0.5)


class Score(unittest.TestCase):
    def truth_as_forecast(self, t, factor=1.0):
        mx, _ = data.load_mx(t)
        return {"origins": {str(o): {"seconds": 0, "forecast": {f"{g}|{s}": [[v * factor for v in by_year[o + 1 + h]] for h in range(t["horizon"])]
                                                                for (g, s), by_year in mx.items()}} for o in t["origins"]}}

    def test_perfect_forecast_scores_zero_and_a_scaled_one_scores_its_log(self):
        t = data.task("eu-mortality-backtest")
        self.assertEqual(score.score(t, self.truth_as_forecast(t))["score"], 0)
        s = score.score(t, self.truth_as_forecast(t, 1.1))
        self.assertAlmostEqual(s["score"], math.log(1.1), places=5)
        self.assertEqual(s["cells"], 3 * 23 * 2 * 45 * 5)

    def test_prospective_is_pending_until_the_target_year_exists(self):
        t = data.task("eu-mortality-2025")
        fc = {"origins": {"2024": {"seconds": 0, "forecast": {f"{g}|{s}": [[0.01] * 85] for g in t["countries"] for s in t["sexes"]}}}}
        self.assertTrue(score.score(t, fc)["pending"])

    def test_malformed_output_is_rejected(self):
        with self.assertRaises(ValueError):
            score.score(data.task("eu-mortality-backtest"), {"origins": {"2008": {}}})


class EndToEnd(unittest.TestCase):
    """Runs real submissions through the local sandbox (CI's docker sandbox runs the same code)."""

    def run_src(self, src, task="eu-mortality-backtest", slug="zz-test-entry"):
        rel = f"submissions/{task}/{slug}.py"
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(src)
        try:
            return check.check(rel, "local")
        finally:
            p.unlink()

    def test_closed_death_rate_tasks_reject_submissions(self):
        for rel in ("submissions/eu-mortality-backtest/random-walk.py", "submissions/eu-mortality-2025/random-walk.py"):
            v = check.check(rel, "local")
            self.assertEqual(v["verdict"], "rejected", rel)
            self.assertIn("closed", v["reason"])

    def test_senescent_baseline_scores_and_is_deterministic(self):
        src = GOOD_DOC + "import numpy as np\ndef forecast(h, n):\n    rate = float(np.mean(h.y_train))\n    return {i: rate for i in h.ids_score}\n"
        a = self.run_src(src, task="senescent-cells")
        b = self.run_src(src, task="senescent-cells")
        self.assertIn(a["verdict"], check.OK)
        self.assertEqual(a["forecastSha256"], b["forecastSha256"])

    def test_errors_and_bad_shapes_are_rejected_with_a_reason(self):
        v = self.run_src(GOOD_DOC + "def forecast(h, n):\n    raise RuntimeError('boom')\n", task="senescent-cells")
        self.assertEqual(v["verdict"], "rejected")
        self.assertIn("boom", v["reason"])
        v = self.run_src(GOOD_DOC + "def forecast(h, n):\n    return {}\n", task="senescent-cells")
        self.assertEqual(v["verdict"], "rejected")
        self.assertIn("keys", v["reason"])
        v = self.run_src(GOOD_DOC + "def forecast(h, n):\n    return {i: 2.0 for i in h.ids_score}\n", task="senescent-cells")
        self.assertIn("probability", v["reason"])

    def test_bad_paths_and_unknown_tasks(self):
        self.assertEqual(check.check("submissions/eu-mortality-backtest/Bad_Name.py", "local")["verdict"], "rejected")
        self.assertIn("no task", check.check("submissions/no-such-task/abc.py", "local")["reason"])

    def test_prospective_submission_is_locked_when_the_task_is_open(self):
        rel = "submissions/eu-mortality-2025/random-walk.py"
        self.assertIn("closed", check.check(rel, "local")["reason"])


if __name__ == "__main__":
    unittest.main()
