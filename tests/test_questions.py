"""Tests for the open-questions list. Run: python3 -I -m unittest discover -s tests -t . -v"""
import copy, json, unittest

from tools import build_questions as bq

DATA = json.loads(bq.SRC.read_text())


class Questions(unittest.TestCase):
    def test_the_list_is_valid_and_the_outputs_are_current(self):
        self.assertEqual(bq.validate(DATA), [])
        self.assertEqual(bq.main(check=True), 0)

    def test_every_question_is_dated_and_sourced(self):
        for q in DATA["questions"]:
            self.assertRegex(q["statusAsOf"], r"^\d{4}-\d\d-\d\d$", q["id"])
            self.assertTrue(q["sources"], q["id"])
            for label, url in q["sources"]:
                self.assertTrue(url.startswith("https://"), q["id"])

    def test_all_seven_sens_classes_have_questions(self):
        sens = {a["id"] for a in DATA["areas"] if a["sens"]}
        self.assertEqual(len(sens), 7)
        self.assertTrue(sens <= {q["area"] for q in DATA["questions"]})

    def test_counts_add_up(self):
        c = bq.counts(DATA)["all"]
        self.assertEqual(c["open"] + c["partial"] + c["answered"], c["total"])
        self.assertEqual(c["outstanding"], c["total"] - c["answered"])
        self.assertEqual(sum(t["total"] for t in bq.counts(DATA)["rungs"].values()), c["total"])

    def test_rejects_bad_entries(self):
        def errors(change):
            d = copy.deepcopy(DATA)
            change(d["questions"][0])
            return " ".join(bq.validate(d))
        self.assertIn("source", errors(lambda q: q.update(sources=[])))
        self.assertIn("https", errors(lambda q: q.update(sources=[["x", "javascript:alert(1)"]])))
        self.assertIn("status", errors(lambda q: q.update(status="solved")))
        self.assertIn("statusAsOf", errors(lambda q: q.update(statusAsOf="soon")))
        self.assertIn("question mark", errors(lambda q: q.update(question="Not a question at all.")))
        self.assertIn("needs", errors(lambda q: q.update(needs=["no-such-question"])))
        self.assertIn("rung", errors(lambda q: q.update(rung="immortality")))

    def test_rejects_a_needs_loop(self):
        d = copy.deepcopy(DATA)
        a, b = d["questions"][0], d["questions"][1]
        a["needs"], b["needs"] = [b["id"]], [a["id"]]
        self.assertTrue(any("loop" in m for m in bq.validate(d)))


if __name__ == "__main__":
    unittest.main()
