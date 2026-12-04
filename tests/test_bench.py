"""Tests for the checker. Run: python3 -I -m unittest discover -s tests -t . -v"""
import csv, json, math, pathlib, shutil, tempfile, unittest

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
            self.assertEqual(lint.lint(f, data.entry_of(data.task(f.parent.name)))["errors"], [], f)

    def test_response_tasks_need_predict(self):
        e = lint.lint(write(GOOD_DOC + "def forecast(h, n):\n    return {}\n"), "predict")["errors"]
        self.assertTrue(any("predict(train, target)" in x for x in e))
        self.assertFalse(lint.lint(ROOT / "tasks" / "senescence-transfer" / "TEMPLATE.py", "predict")["ok"])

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


class Response(unittest.TestCase):
    """The senescence-transfer task: what reaches the sandbox, and how it is scored."""
    t = data.task("senescence-transfer")

    def test_held_out_senescent_samples_never_reach_the_sandbox(self):
        snap = data.load_response(self.t)
        for fold, payload in prepare.response_inputs(self.t):
            held = {s["gsm"] for s in snap["samples"] if s["model"] == fold and s["role"] == "senescent"}
            given = {s["gsm"] for s in payload["train"]["samples"]} | {c["gsm"] for c in payload["target"]["controls"]}
            self.assertFalse(held & given, fold)
            self.assertNotIn(fold, {s["model"] for s in payload["train"]["samples"]})
            self.assertEqual(len(payload["train"]["log2cpm"]), len(payload["train"]["samples"]))
            self.assertEqual({len(r) for r in payload["train"]["log2cpm"]}, {len(payload["genes"])})

    def test_models_sharing_controls_are_left_out_together(self):
        snap = data.load_response(self.t)
        self.assertNotIn("imr90-rs", data.training_models(snap, "imr90-ir"))
        self.assertNotIn("imr90-ir", data.training_models(snap, "imr90-rs"))
        self.assertEqual(len(data.training_models(snap, "wi38-ir")), 7)

    def truth(self, f=lambda x: x):
        snap = data.load_response(self.t)
        return {"origins": {m: {"seconds": 0, "forecast": [f(x) for x in data.fold_change(snap, m)]} for m in self.t["folds"]}}

    def test_truth_scores_one_negated_minus_one_constant_zero(self):
        self.assertAlmostEqual(score.score(self.t, self.truth())["score"], 1.0, places=5)
        self.assertAlmostEqual(score.score(self.t, self.truth(lambda x: -x))["score"], -1.0, places=5)
        self.assertEqual(score.score(self.t, self.truth(lambda x: 0.5))["score"], 0)

    def test_malformed_predictions_are_rejected(self):
        bad = self.truth()
        bad["origins"]["wi38-ir"]["forecast"] = bad["origins"]["wi38-ir"]["forecast"][:-1]
        with self.assertRaises(ValueError):
            score.score(self.t, bad)
        with self.assertRaises(ValueError):
            score.score(self.t, {"origins": {"wi38-ir": {"forecast": []}}})

    def test_snapshot_hash_is_checked(self):
        src = data.source("casella2019-senescence")
        p = ROOT / src["samples"]
        saved = p.read_bytes()
        try:
            p.write_bytes(saved + b"x")
            with self.assertRaises(ValueError):
                data.load_response(self.t)
        finally:
            p.write_bytes(saved)


class MoreResponseTasks(unittest.TestCase):
    """senescence-cross-study (train on one lab, score on another) and mito-stress-response (held-out donor)."""

    def test_cross_study_trains_on_the_first_study_only(self):
        t = data.task("senescence-cross-study")
        snap = data.load_response(t)
        for fold, payload in prepare.response_inputs(t):
            studies = {s["study"] for s in payload["train"]["samples"]}
            self.assertEqual(studies, {"casella2019-senescence"}, fold)
            self.assertEqual(payload["target"]["study"], "marthandan2016-senescence")
            held = {s["gsm"] for s in snap["samples"] if s["model"] == fold and s["role"] != "control"}
            self.assertFalse(held & {s["gsm"] for s in payload["train"]["samples"]})
        self.assertEqual(len(snap["genes"]), len(set(snap["genes"])))
        self.assertLess(len(snap["genes"]), 12409)  # the genes scored in both studies

    def test_mito_folds_leave_the_whole_donor_out(self):
        t = data.task("mito-stress-response")
        snap = data.load_response(t)
        for fold, payload in prepare.response_inputs(t):
            donor = fold.split("-")[0].upper()
            self.assertNotIn(donor, {s["cell_line"] for s in payload["train"]["samples"]}, fold)
            self.assertTrue(payload["target"]["controls"])
            treated = {s["gsm"] for s in snap["samples"] if s["model"] == fold and s["role"] == "treated"}
            given = {s["gsm"] for s in payload["train"]["samples"]} | {c["gsm"] for c in payload["target"]["controls"]}
            self.assertFalse(treated & given, fold)

    def test_truth_scores_one_on_both(self):
        for tid in ("senescence-cross-study", "mito-stress-response", "reprogramming-response", "culture-aging-trajectory",
                    "mtdna-heteroplasmy", "lysosomal-storage-response", "senescence-onset"):
            t = data.task(tid)
            snap = data.load_response(t)
            out = {"origins": {m: {"seconds": 0, "forecast": data.fold_change(snap, m)} for m in t["folds"]}}
            self.assertAlmostEqual(score.score(t, out)["score"], 1.0, places=5, msg=tid)

    def test_trajectory_gets_early_samples_in_time_order_and_never_late_ones(self):
        t = data.task("culture-aging-trajectory")
        snap = data.load_response(t)
        order = [s["gsm"] for s in snap["samples"]]
        for fold, payload in prepare.response_inputs(t):
            given = [c["gsm"] for c in payload["target"]["controls"]]
            self.assertEqual(len(given), 3)
            self.assertEqual(given, sorted(given, key=order.index), fold)
            late = {s["gsm"] for s in snap["samples"] if s["model"] == fold and s["role"] == "late"}
            self.assertFalse(late & ({s["gsm"] for s in payload["train"]["samples"]} | set(given)))

    def test_heteroplasmy_folds_hide_their_line_and_carry_its_dose(self):
        t = data.task("mtdna-heteroplasmy")
        snap = data.load_response(t)
        for fold, payload in prepare.response_inputs(t):
            self.assertEqual(payload["target"]["dose"], float(fold.split("-")[1]))
            mutant = {s["gsm"] for s in snap["samples"] if s["model"] == fold and s["role"] == "treated"}
            self.assertFalse(mutant & {s["gsm"] for s in payload["train"]["samples"]}, fold)
            self.assertIn("het-100", {s["model"] for s in payload["train"]["samples"]})

    def test_lysosomal_folds_leave_out_every_model_of_the_donor(self):
        t = data.task("lysosomal-storage-response")
        for fold, payload in prepare.response_inputs(t):
            donor = fold.split("-")[0].upper()
            self.assertNotIn(donor, {s["cell_line"] for s in payload["train"]["samples"]}, fold)
        snap = data.load_response(t)
        self.assertEqual(len(data.training_models(snap, "l40-sucrose-14d", t)), 2)
        self.assertEqual(len(data.training_models(snap, "f1-sucrose-14d", t)), 4)

    def test_onset_folds_never_train_on_their_day_or_later(self):
        t = data.task("senescence-onset")
        for fold, payload in prepare.response_inputs(t):
            day = payload["target"]["dose"]
            days = {s["dose"] for s in payload["train"]["samples"] if s.get("dose") is not None}
            self.assertTrue(days and max(days) < day, (fold, days))
            self.assertIn("rs-pdl57", {s["model"] for s in payload["train"]["samples"]})

    def test_reprogramming_is_ranked_beyond_the_average_response(self):
        t = data.task("reprogramming-response")
        v = check.check("submissions/reprogramming-response/mean-shift.py", "local")
        self.assertEqual(v["score"], 0.0)
        self.assertGreater(v["pearson"], 0.5)
        for fold, payload in prepare.response_inputs(t):
            donor = fold.split("-")[0].upper()
            self.assertNotIn(donor, {s["cell_line"] for s in payload["train"]["samples"]}, fold)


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
        p.write_text(src)
        try:
            return check.check(rel, "local")
        finally:
            p.unlink()

    def test_baseline_scores_and_is_deterministic(self):
        rel = "submissions/eu-mortality-backtest/random-walk.py"
        a, b = check.check(rel, "local"), check.check(rel, "local")
        self.assertIn(a["verdict"], check.OK)
        self.assertEqual(a["forecastSha256"], b["forecastSha256"])

    def test_errors_and_bad_shapes_are_rejected_with_a_reason(self):
        v = self.run_src(GOOD_DOC + "def forecast(h, n):\n    raise RuntimeError('boom')\n")
        self.assertEqual(v["verdict"], "rejected")
        self.assertIn("boom", v["reason"])
        v = self.run_src(GOOD_DOC + "import numpy as np\ndef forecast(h, n):\n    return {k: np.ones((n, 3)) for k in h.series}\n")
        self.assertEqual(v["verdict"], "rejected")
        self.assertIn("shape", v["reason"])
        v = self.run_src(GOOD_DOC + "import numpy as np\ndef forecast(h, n):\n    return {k: -np.ones((n, len(h.ages))) for k in h.series}\n")
        self.assertIn("positive", v["reason"])

    def test_bad_paths_and_unknown_tasks(self):
        self.assertEqual(check.check("submissions/eu-mortality-backtest/Bad_Name.py", "local")["verdict"], "rejected")
        self.assertIn("no task", check.check("submissions/no-such-task/abc.py", "local")["reason"])

    def test_response_baseline_runs_and_is_deterministic(self):
        rel = "submissions/senescence-transfer/mean-shift.py"
        a, b = check.check(rel, "local"), check.check(rel, "local")
        self.assertIn(a["verdict"], check.OK)
        self.assertEqual(a["forecastSha256"], b["forecastSha256"])
        self.assertEqual(a["residual"], 0.0)
        self.assertEqual(sorted(a["perOrigin"]), sorted(data.task("senescence-transfer")["folds"]))

    def test_response_errors_are_rejected_with_a_reason(self):
        t = "senescence-transfer"
        v = self.run_src(GOOD_DOC + "def predict(train, target):\n    raise RuntimeError('boom')\n", task=t)
        self.assertEqual((v["verdict"], "boom" in v["reason"]), ("rejected", True))
        v = self.run_src(GOOD_DOC + "import numpy as np\ndef predict(train, target):\n    return np.zeros(3)\n", task=t)
        self.assertIn("shape", v["reason"])
        v = self.run_src(GOOD_DOC + "import numpy as np\ndef predict(train, target):\n    return train.lfc[0] * np.nan\n", task=t)
        self.assertIn("finite", v["reason"])
        v = self.run_src(GOOD_DOC + "def forecast(h, n):\n    return {}\n", task=t)
        self.assertIn("predict", v["reason"])

    def test_higher_is_better_records(self):
        t = data.task("senescence-transfer")
        self.assertEqual(check.needed(t, 0.4), 0.405)
        self.assertEqual(check.needed(data.task("eu-mortality-backtest"), 0.1), 0.099)

    def test_prospective_submission_is_locked(self):
        rel = "submissions/eu-mortality-2025/random-walk.py"
        self.assertEqual(check.check(rel, "local")["verdict"], "locked")

    def test_table_tasks_hide_labels_and_score_a_baseline(self):
        cases = {
            "cell-loss-fibers": ("median-by-type.py", ["MYH1", "MYH2_MYH1", "MYH2", "MYH7"]),
            "methylation-age": ("median-age.py", ["age_years"]),
            "senescent-cells-screen": ("balanced-logistic.py", ["senolytic"]),
        }
        for tid, (slug, cols) in cases.items():
            with self.subTest(task=tid):
                t = data.task(tid)
                root = data.table_root(t)
                header = (root / "public" / "test-x.csv").read_text().splitlines()[0].split(",")
                for col in cols:
                    self.assertNotIn(col, header)
                if tid == "senescent-cells-screen":
                    self.assertNotIn("Library", header)
                    self.assertNotIn("Source", header)
                def ids(path):
                    with path.open(newline="") as handle:
                        return {r["id"] for r in csv.DictReader(handle)}

                train, test, truth = ids(root / "public" / "train-x.csv"), ids(root / "public" / "test-x.csv"), ids(root / "referee" / "truth.csv")
                self.assertTrue(train.isdisjoint(test))
                self.assertEqual(test, truth)
                mounted = prepare.write(t, pathlib.Path(tempfile.mkdtemp()))
                self.assertEqual(mounted, ["train-x.csv", "train-y.csv", "test-x.csv"])
                v = check.check(f"submissions/{tid}/{slug}", "local")
                self.assertIn(v["verdict"], check.OK)
                self.assertGreater(v["score"], 0)
                self.assertEqual(v["cells"], len(test) * len(cols))


if __name__ == "__main__":
    unittest.main()
