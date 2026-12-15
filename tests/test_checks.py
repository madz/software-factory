import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class Checker(unittest.TestCase):
    def invoke(self, text, mode="check-merge"):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "run.json"
            file.write_bytes(text.encode())
            result = subprocess.run([sys.executable, "tools/check.py", mode, str(file)],
                                    capture_output=True, text=True)
            self.assertEqual(file.read_bytes(), text.encode())
            self.assertEqual(list(file.parent.iterdir()), [file])
            self.assertNotIn("Traceback", result.stderr)
            return result

    def test_cli(self):
        self.assertTrue(Path("tools/check.py").is_file())
        for mode in ["check-run", "check-merge"]:
            result = self.invoke(Path("examples/snapshot.json").read_text(), mode)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("live", result.stdout.lower())
            self.assertEqual(self.invoke("{}", mode).returncode, 1)

    def test_malformed(self):
        for text in ["{", "[]", '{"head":"a","head":"b"}', '{"x":NaN}', '{"approval":false}']:
            result = self.invoke(text)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Invalid", result.stderr)

    def setUpRecord(self):
        from tools.check import check_merge, check_run
        self.run_check, self.merge_check = check_run, check_merge
        return json.loads(Path("examples/snapshot.json").read_text())

    def test_design_changes_require_approval(self):
        data = self.setUpRecord()
        self.assertEqual(self.run_check(data), [])
        data["design"]["revision"] = "unapproved-revision"
        self.assertTrue(self.run_check(data))

    def test_push_invalidates_merge(self):
        data = self.setUpRecord()
        self.assertEqual(self.merge_check(data), [])
        data["pr"]["head"] = "f" * 40
        self.assertNotEqual(data["pr"]["head"], data["head"])
        self.assertTrue(self.merge_check(data))

    def test_incomplete_run(self):
        for key in ("approval", "criteria", "assignments", "design", "base", "head"):
            with self.subTest(key=key):
                data = self.setUpRecord()
                del data[key]
                self.assertTrue(self.run_check(data))
                self.assertTrue(self.merge_check(data))
        for collection, key, value in [
            ("assignments","owner"," "), ("assignments","attempt",3),
            ("criteria","evidence",""), ("criteria","head","f"*40),
            ("criteria","result","unknown"), ("assignments","paths",[]),
            ("assignments","state","running"), ("assignments","paths",["../x"])
        ]:
            data = self.setUpRecord()
            data[collection][0][key] = value
            self.assertTrue(self.run_check(data), key)
        data = self.setUpRecord()
        data["criteria"] = []
        self.assertTrue(self.run_check(data))

    def test_ownership(self):
        data = self.setUpRecord()
        other = dict(data["assignments"][0], id="T2", owner="B", paths=["src"])
        data["assignments"].append(other)
        self.assertTrue(self.run_check(data))
        other["wave"] = 2
        self.assertEqual(self.run_check(data), [])

    def test_required_checks(self):
        for outcome in ("pending","skipped","neutral","failure","cancelled","unknown"):
            data = self.setUpRecord()
            data["pr"]["checks"]["ci/unit"] = outcome
            self.assertTrue(self.merge_check(data), outcome)
        data = self.setUpRecord()
        data["pr"]["checks"] = {}
        self.assertTrue(self.merge_check(data))
        data["pr"]["required_checks"] = []
        self.assertEqual(self.merge_check(data), [])
        data["pr"]["policy_known"] = False
        self.assertTrue(self.merge_check(data))

    def test_merge_conditions(self):
        for key, value in [("base","e"*40), ("review","changes_requested"),
                           ("review","pending"), ("blocking_threads",1),
                           ("conflicts",True), ("draft",True), ("state","closed"),
                           ("evidence_shared",False), ("checked_head","c"*40),
                           ("policy_known",False), ("review","not_required"),
                           ("required_checks",["ci/unit","ci/unit"])]:
            with self.subTest(key=key, value=value):
                data = self.setUpRecord()
                data["pr"][key] = value
                self.assertTrue(self.merge_check(data))
        data = self.setUpRecord()
        data["pr"].update(review_required=False, review="not_required")
        self.assertEqual(self.merge_check(data), [])
        for mode in ("local", "draft", "ready"):
            data["scope"] = mode
            self.assertTrue(self.merge_check(data))

    def test_missing_policy_or_proof_field(self):
        record = self.setUpRecord()
        for field in record["pr"]:
            data = self.setUpRecord()
            del data["pr"][field]
            self.assertTrue(self.merge_check(data), field)
