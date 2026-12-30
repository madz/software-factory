import json
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from tools.board import build_model, render
from tools.check import check_loop

HEAD, OLD = "a" * 40, "b" * 40


def task(task_id, state, wave=1, **extra):
    return {"id": task_id, "owner": "UI", "paths": [f"src/{task_id}"], "attempt": 1,
            "wave": wave, "state": state, **extra}


def embedded(page):
    return json.loads(re.search(rb'id="run-data">(.*?)</script>', page, re.S).group(1))


class Model(unittest.TestCase):
    def example(self, name="snapshot"):
        return json.loads(Path("examples", name + ".json").read_text(encoding="utf-8"))

    def statuses(self, data, kind="tasks"):
        return {row["id"]: row["status"] for row in build_model(data)[kind]}

    def stages(self, data):
        return {row["name"]: row["status"] for row in build_model(data)["stages"]}

    def test_task_statuses(self):
        rows = [task("T1", "done"), task("T2", "blocked"),
                task("T3", "waiting", 2, depends_on=["T1"]),
                task("T4", "ready", 2, depends_on=["T1", "T2"]),
                task("T5", "needs correction"), task("T6", "Done"), task("T7", "pending", 2)]
        data = {"assignments": rows, "planned_tasks": ["T1", "T9"]}
        self.assertEqual(self.statuses(data), {
            "T1": "done", "T2": "blocked", "T3": "ready", "T4": "waiting",
            "T5": "needs_correction", "T6": "unknown", "T7": "waiting", "T9": "not_assigned"})
        model = {row["id"]: row for row in build_model(data)["tasks"]}
        self.assertEqual(model["T4"]["unmet"], ["T2"])
        self.assertFalse(model["T2"]["planned"])

    def test_criteria_need_the_current_revision(self):
        rows = [{"id": "C1", "task": "T1", "result": "passed", "head": HEAD, "evidence": "a"},
                {"id": "C2", "task": "T1", "result": "passed", "head": OLD, "evidence": "b"},
                {"id": "C3", "task": "T1", "result": "failed", "head": HEAD, "evidence": "c"}]
        data = {"head": HEAD, "criteria": rows, "planned_criteria": ["C1", "C4"]}
        self.assertEqual(self.statuses(data, "criteria"),
                         {"C1": "passed", "C2": "stale", "C3": "failed", "C4": "unverified"})
        del data["head"]
        self.assertEqual(self.statuses(data, "criteria")["C1"], "stale")

    def test_board_agrees_with_the_gate(self):
        for name, verdict in (("snapshot", "complete"), ("run-in-progress", "in_progress")):
            data = self.example(name)
            model = build_model(data)
            self.assertEqual((model["reasons"], model["halts"]), check_loop(data))
            self.assertEqual(model["verdict"], verdict)
        data["loop"]["status"] = "blocked"
        self.assertEqual(build_model(data)["verdict"], "halted")

    def test_missing_data_never_reads_as_finished(self):
        for key in self.example():
            if key == "pr":  # check-loop does not require a PR
                continue
            data = self.example()
            del data[key]
            with self.subTest(key=key):
                self.assertNotEqual(build_model(data)["verdict"], "complete")
        self.assertEqual(set(self.stages({}).values()), {"not_recorded"})

    def test_stages(self):
        data = self.example()
        expected = {name: "done" for name in ("design", "plan", "build", "verify", "proof", "pr")}
        self.assertEqual(self.stages(data), {**expected, "merge": "ready"})
        data["pr"]["checks"] = {}
        self.assertEqual(self.stages(data)["merge"], "waiting")
        data["verification"]["head"] = OLD
        data["proof"]["redacted"] = False
        data["approval"]["revision"] = "D1"
        stages = self.stages(data)
        self.assertEqual([stages[k] for k in ("verify", "proof", "design")],
                         ["stale", "in_progress", "in_progress"])
        data["stages"] = {"grill": "done", "verify": "done"}
        self.assertEqual(self.stages(data)["grill"], "done")
        self.assertEqual(self.stages(data)["verify"], "stale", "recorded evidence must win")
        self.assertEqual(self.stages({"scope": "local"})["merge"], "out_of_scope")

    def test_text_cannot_become_markup(self):
        attack = "</script><img src=x onerror=alert(1)>&\u2028end"
        page = render(json.dumps({"title": attack}).encode())
        self.assertNotIn(b"<img", page)
        self.assertEqual(page.count(b"</script>"), 2)
        self.assertEqual(embedded(page)["title"], attack)
        self.assertNotIn(b"innerHTML", page)

    def test_example_is_current_and_offline(self):
        page = Path("examples/board.html").read_bytes()
        self.assertEqual(page, render(Path("examples/run-in-progress.json").read_bytes()),
                         "Run: python3 tools/board.py examples/run-in-progress.json -o examples/board.html")
        self.assertNotRegex(page.decode(), r"(src|href)=|@import|url\(['\"]?http")
        self.assertIn(b"default-src 'none'", page)


class CommandLine(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.run_file = self.dir / "run.json"
        self.board = self.dir / "run.board.html"

    def invoke(self, text, *args):
        self.run_file.write_text(text, encoding="utf-8")
        result = subprocess.run([sys.executable, "tools/board.py", str(self.run_file), *args],
                                capture_output=True, text=True)
        self.assertEqual(self.run_file.read_text(encoding="utf-8"), text)
        self.assertNotIn("Traceback", result.stderr)
        return result.returncode

    def test_writes_partial_runs(self):
        self.assertEqual(self.invoke("{}"), 0)
        self.assertEqual(self.invoke('{"title":"Second"}'), 0)
        self.assertEqual(embedded(self.board.read_bytes())["title"], "Second")
        self.assertEqual(len(list(self.dir.iterdir())), 2)

    def test_invalid_input_writes_nothing(self):
        for text in ("{", "[]", '{"head":"a","head":"b"}', '{"assignments":{}}', '{"pr":[]}',
                     '{"stages":[]}', '{"planned_tasks":[{}]}'):
            with self.subTest(text=text):
                self.assertEqual(self.invoke(text), 2)
                self.assertFalse(self.board.exists())

    def test_refuses_to_replace_other_files(self):
        self.assertEqual(self.invoke("{}", "-o", str(self.run_file)), 2)
        other = self.dir / "notes.html"
        other.write_text("mine")
        self.assertEqual(self.invoke("{}", "-o", str(other)), 2)
        self.assertEqual(other.read_text(), "mine")

    def wait_for(self, condition):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if condition():
                return
            time.sleep(0.05)
        self.fail("timed out")

    @unittest.skipIf(sys.platform == "win32", "POSIX signals")
    def test_watch_updates_keeps_last_good_board_and_stops(self):
        def board():
            return embedded(self.board.read_bytes()) if self.board.exists() else {}

        self.run_file.write_text('{"title":"One"}')
        with (self.dir / "log").open("w+") as log:
            process = subprocess.Popen([sys.executable, "tools/board.py", str(self.run_file), "--watch"],
                                       stdout=log, stderr=log)
            try:
                self.wait_for(lambda: board().get("title") == "One" and board()["live"])
                self.run_file.write_text('{"title":"Two"}')
                self.wait_for(lambda: board()["title"] == "Two")
                self.run_file.write_text('{"title":')
                self.wait_for(lambda: "Kept the last good board" in Path(log.name).read_text())
                self.assertEqual(board()["title"], "Two")
                process.send_signal(signal.SIGTERM)
                self.assertEqual(process.wait(10), 0)
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait()
        self.assertEqual((board()["title"], board()["live"]), ("Two", False))


if __name__ == "__main__":
    unittest.main()
