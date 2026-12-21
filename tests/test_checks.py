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
        for mode in ["check-run", "check-merge", "check-loop"]:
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
        from tools.check import check_loop, check_merge, check_run
        self.run_check, self.merge_check, self.loop_check = check_run, check_merge, check_loop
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

    def test_legacy_v1_snapshot_stays_compatible_with_run_and_merge(self):
        data = self.setUpRecord()
        for key in ("planned_tasks", "planned_criteria", "verification", "proof", "loop"):
            del data[key]
        del data["assignments"][0]["depends_on"]
        self.assertEqual(self.run_check(data), [])
        self.assertEqual(self.merge_check(data), [])
        errors, halts = self.loop_check(data)
        self.assertTrue(errors)
        self.assertEqual(halts, [])

    def test_check_loop_enforces_plan_dag_and_verification(self):
        data = self.setUpRecord()
        self.assertEqual(self.loop_check(data), ([], []))
        # Dropped planned task or criterion blocks loop exit.
        dropped_task = self.setUpRecord()
        dropped_task["planned_tasks"].append("T2")
        errors, halts = self.loop_check(dropped_task)
        self.assertTrue(any("T2" in e for e in errors))
        self.assertEqual(halts, [])
        dropped_crit = self.setUpRecord()
        dropped_crit["planned_criteria"].append("C2")
        errors, halts = self.loop_check(dropped_crit)
        self.assertTrue(any("C2" in e for e in errors))
        self.assertEqual(halts, [])
        # Cyclic dependencies or inverted waves fail.
        cyclic = self.setUpRecord()
        cyclic["planned_tasks"] = ["T1", "T2"]
        cyclic["assignments"] = [
            {"id": "T1", "wave": 1, "depends_on": ["T2"], "owner": "A", "paths": ["src/a.ts"], "attempt": 1, "state": "done"},
            {"id": "T2", "wave": 2, "depends_on": ["T1"], "owner": "B", "paths": ["src/b.ts"], "attempt": 1, "state": "done"},
        ]
        errors, _ = self.loop_check(cyclic)
        self.assertTrue(any("cycle" in e for e in errors))
        # Verification failures block completion.
        for key, value in [
            ("backend_isolated", False), ("seeded", False),
            ("e2e_status", "failed"), ("teardown_confirmed", False),
            ("head", "f" * 40),
            ("execution_surface", "headless_only"), ("execution_surface", "script_only"),
            ("backend_target", "production"),
        ]:
            with self.subTest(verification_key=key, value=value):
                bad = self.setUpRecord()
                bad["verification"][key] = value
                errors, halts = self.loop_check(bad)
                self.assertTrue(errors)
                self.assertEqual(halts, [])
        # Valid real execution surfaces and non-production backend targets pass.
        for surface, target in [
            ("localhost_browser", "local_emulator"),
            ("phone_emulator", "local_server"),
            ("phone_simulator", "authorized_staging"),
        ]:
            with self.subTest(surface=surface, target=target):
                ok = self.setUpRecord()
                ok["verification"]["execution_surface"] = surface
                ok["verification"]["backend_target"] = target
                self.assertEqual(self.loop_check(ok), ([], []))
        # Proof report failures block completion.
        for key, value in [
            ("self_contained", False), ("redacted", False),
            ("shared_chat", False), ("issue_status", "unknown"),
            ("head", "f" * 40), ("report", " "),
        ]:
            with self.subTest(proof_key=key, value=value):
                bad = self.setUpRecord()
                bad["proof"][key] = value
                errors, halts = self.loop_check(bad)
                self.assertTrue(errors)
                self.assertEqual(halts, [])
        # Local scope cannot claim posted GitHub issue proof; non-local scope cannot use local_only.
        local_posted = self.setUpRecord()
        local_posted["scope"] = "local"
        local_posted["proof"]["issue_status"] = "posted"
        self.assertTrue(self.loop_check(local_posted)[0])
        local_posted["proof"]["issue_status"] = "local_only"
        self.assertEqual(self.loop_check(local_posted), ([], []))
        full_local_only = self.setUpRecord()
        full_local_only["proof"]["issue_status"] = "local_only"
        self.assertTrue(self.loop_check(full_local_only)[0])

    def test_check_loop_circuit_breaker_and_halt_exit_code(self):
        for mutator in (
            lambda d: d["loop"].update(consecutive_stalls=3),
            lambda d: d["loop"].update(status="blocked"),
            lambda d: d["loop"].update(status="handoff_emitted"),
            lambda d: d["loop"].update(status="authorized_stop"),
            lambda d: d["loop"].update(iteration=9),
            lambda d: d["loop"].update(status="in_progress", iteration=8),
        ):
            data = self.setUpRecord()
            mutator(data)
            result = self.invoke(json.dumps(data), mode="check-loop")
            self.assertEqual(result.returncode, 3, result.stdout)
            self.assertIn("Halted:", result.stdout)
        # Completing on the final allowed iteration still succeeds.
        final_iter = self.setUpRecord()
        final_iter["loop"].update(status="complete", iteration=8)
        self.assertEqual(self.invoke(json.dumps(final_iter), mode="check-loop").returncode, 0)
        # Local diff_fingerprint mismatch invalidates E2E verification and proof.
        stale_tree = self.setUpRecord()
        stale_tree["diff_fingerprint"] = "sha256:new-edit"
        stale_tree["verification"]["diff_fingerprint"] = "sha256:old-edit"
        stale_tree["proof"]["diff_fingerprint"] = "sha256:new-edit"
        self.assertEqual(self.invoke(json.dumps(stale_tree), mode="check-loop").returncode, 1)
        stale_tree["verification"]["diff_fingerprint"] = "sha256:new-edit"
        stale_tree["proof"]["diff_fingerprint"] = "sha256:old-edit"
        self.assertEqual(self.invoke(json.dumps(stale_tree), mode="check-loop").returncode, 1)
        stale_tree["proof"]["diff_fingerprint"] = "sha256:new-edit"
        self.assertEqual(self.invoke(json.dumps(stale_tree), mode="check-loop").returncode, 0)
        in_progress = self.setUpRecord()
        in_progress["loop"]["status"] = "in_progress"
        result = self.invoke(json.dumps(in_progress), mode="check-loop")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Continue:", result.stdout)
