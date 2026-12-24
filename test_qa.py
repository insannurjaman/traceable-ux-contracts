import json, unittest
from pathlib import Path
from qa import evaluate

class TestContracts(unittest.TestCase):
    def setUp(self):
        self.fixtures = {f["id"]: f for f in json.loads(Path("fixtures.json").read_text())}
    def test_baseline_passes(self):
        for name in ("modal-pass", "form-pass", "retry-pass"):
            self.assertEqual(evaluate(self.fixtures[name])["findings"], [])
    def test_modal_failure(self):
        self.assertEqual(evaluate(self.fixtures["modal-fail"])["findings"], ["FOCUS_ENTRY","FOCUS_ESCAPE","TAB_SEQUENCE","FOCUS_RESTORE"])
    def test_form_failure(self):
        self.assertEqual(evaluate(self.fixtures["form-fail"])["findings"], ["ERROR_VISIBILITY","ERROR_ASSOCIATION","ERROR_FOCUS","INPUT_LOSS","STALE_ERROR"])
    def test_retry_failure(self):
        self.assertEqual(evaluate(self.fixtures["retry-fail"])["findings"], ["DUPLICATE_DISPATCH","FAILURE_FEEDBACK","RETRY_UNAVAILABLE","INPUT_LOSS","UNRESOLVED_PENDING"])
    def test_retry_missed_dispatch(self):
        trial = self.fixtures["retry-pass"] | {"after_retry_dispatches":1}
        self.assertIn("RETRY_DISPATCH", evaluate(trial)["findings"])
    def test_declared_successor(self):
        trial = self.fixtures["modal-pass"] | {"restored":"next","expected_restore":"next"}
        self.assertEqual(evaluate(trial)["status"],"pass")
    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            evaluate({"kind":"unknown"})
    def test_backward_only_regression(self):
        trial = self.fixtures["modal-pass"] | {"reverse":["cancel","outside","title"]}
        self.assertIn("FOCUS_ESCAPE", evaluate(trial)["findings"])
if __name__ == "__main__":
    unittest.main()
