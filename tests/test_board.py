from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from tools.board import (LABELS, append_history, build_model, parse, public_summary,
                         read_events, render)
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
            if key in ("pr", "grill", "blockers"):  # Optional in check-loop
                continue
            data = self.example()
            del data[key]
            with self.subTest(key=key):
                self.assertNotEqual(build_model(data)["verdict"], "complete")
        self.assertEqual(set(self.stages({}).values()), {"not_recorded"})

    def test_stages(self):
        data = self.example()
        expected = {name: "done" for name in ("design", "plan", "build", "verify", "proof", "pr",
                                          "grill", "review")}
        self.assertEqual(self.stages(data), {**expected, "merge": "ready"})
        data["pr"]["checks"] = {}
        self.assertEqual(self.stages(data)["merge"], "waiting")
        data["verification"]["head"] = OLD
        data["proof"]["redacted"] = False
        data["approval"]["revision"] = "D1"
        stages = self.stages(data)
        self.assertEqual([stages[k] for k in ("verify", "proof", "design")],
                         ["stale", "in_progress", "in_progress"])
        data["review"]["findings"].append(
            {"id": "R2", "severity": "blocking", "status": "open", "summary": "x"})
        self.assertEqual(self.stages(data)["review"], "needs_correction")
        data["review"]["head"] = OLD
        self.assertEqual(self.stages(data)["review"], "stale")
        data["grill"]["status"] = "in_progress"
        self.assertEqual(self.stages(data)["grill"], "in_progress")
        self.assertEqual(self.stages({"scope": "local"})["merge"], "out_of_scope")

    def test_text_cannot_become_markup(self):
        attack = "</script><img src=x onerror=alert(1)>&\u2028end"
        page = render(parse(json.dumps({"title": attack, "blockers": [
            {"id": "B1", "reason": attack, "owner": "x", "status": "open"}]}).encode()))
        self.assertNotIn(b"<img", page)
        self.assertEqual(page.count(b"</script>"), 2)
        self.assertEqual(embedded(page)["title"], attack)
        self.assertNotIn(b"innerHTML", page)

    def test_title_fallback_is_not_an_explicit_run_id(self):
        self.assertFalse(build_model({"title": "Same"})["explicit_run_id"])
        self.assertTrue(build_model({"title": "Same", "run_id": "Same"})["explicit_run_id"])

    @unittest.skipUnless(shutil.which("node"), "Node.js needed to exercise board timers")
    def test_refresh_timers(self):
        subprocess.run(["node", "tests/board_refresh.js"], check=True)

    def test_example_is_current_and_offline(self):
        page = Path("examples/board.html").read_bytes()
        model = parse(Path("examples/run-in-progress.json").read_bytes())
        events, damaged = read_events(Path("examples/run-in-progress.events.jsonl"), model["run_id"])
        self.assertEqual(damaged, 0)
        self.assertEqual(page, render(model, events=events),
                         "Run: python3 tools/board.py examples/run-in-progress.json -o examples/board.html")
        self.assertNotRegex(page.decode(), r"(src|href)=|@import|url\(['\"]?http")
        self.assertIn(b"default-src 'none'", page)


    def test_every_status_has_a_label_and_a_mark(self):
        tones = re.search(r"const TONES = \{(.*?)\n\};", Path("tools/board.html").read_text(), re.S)
        self.assertEqual(set(re.findall(r"(\w+):\[", tones.group(1))), set(LABELS))

    def test_public_summary_has_no_private_values(self):
        data = self.example("run-in-progress")
        data["assignments"][0]["id"] = data["planned_tasks"][0] = "acme-secret"
        data["criteria"][2]["task"] = "acme-secret"
        for row in data["assignments"]:
            row["depends_on"] = ["acme-secret" if d == "T1" else d for d in row["depends_on"]]
        data["assignments"][1]["state"] = "waiting on acme-corp"
        summary = public_summary(parse(json.dumps(data).encode()))
        self.assertIn('"Task 1 · Done"', summary)
        self.assertIn('"T2 · Unknown state"', summary)
        self.assertIn("n0 --> n2", summary)
        self.assertNotIn("acme", summary)
        private = [data["title"], data["head"][:7], data["base"][:7], "Example", "Blocker", "R2", "B1", "C5", "D2"]
        for row in (*data["assignments"], *data["criteria"], *data["blockers"], *data["review"]["findings"]):
            private += [value for key in ("title", "owner", "note", "reason", "summary", "evidence")
                        if len(value := row.get(key, "")) > 3]
            private += row.get("paths", [])
        for value in private:
            with self.subTest(value=value):
                self.assertNotIn(value, summary)
        self.assertNotIn("mermaid", public_summary(build_model({})))


class History(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = Path(temp.name) / "run.events.jsonl"
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def record(self, state, run="Run", **extra):
        self.now += timedelta(minutes=1)
        model = build_model({"title": run, "assignments": [task("T1", state, **extra)]})
        append_history(self.log, model, self.now)
        return read_events(self.log, run)

    def test_records_changes_once_and_never_rewrites(self):
        self.record("in_progress")
        first = self.log.read_bytes()
        self.record("in_progress")
        self.assertEqual(self.log.read_bytes(), first)
        events, _ = self.record("done", attempt=2)
        self.assertTrue(self.log.read_bytes().startswith(first))
        changes = {(e["kind"], e["id"]): (e["from"], e["to"], e["at"]) for e in events[-3:]}
        self.assertEqual(changes[("task", "T1")], ("in_progress", "done", "2026-01-01T00:03:00Z"))
        self.assertEqual(changes[("attempt", "T1")][:2], (1, 2))

    def test_runs_stay_separate(self):
        self.record("done")
        events, _ = self.record("ready", run="Next")
        self.assertIsNone(next(e for e in events if e["kind"] == "task")["from"])

    def test_damaged_lines_are_counted_and_kept(self):
        self.record("in_progress")
        damaged = self.log.read_bytes() + b'[]\n{"at":"2026-01-01T00:00:00","run":"Run","kind":"task","id":"T1","to":"x"}\n{"at":"20'
        self.log.write_bytes(damaged)
        events, count = self.record("done")
        self.assertEqual(count, 3)
        self.assertTrue(self.log.read_bytes().startswith(damaged))
        self.assertIn(("task", "done"), [(e["kind"], e["to"]) for e in events])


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
                     '{"blockers":{}}', '{"planned_tasks":[{}]}'):
            with self.subTest(text=text):
                self.assertEqual(self.invoke(text), 2)
                self.assertFalse(self.board.exists())

    def test_refuses_to_replace_other_files(self):
        self.assertEqual(self.invoke("{}", "-o", str(self.run_file)), 2)
        other = self.dir / "notes.html"
        other.write_text("mine")
        self.assertEqual(self.invoke("{}", "-o", str(other)), 2)
        self.assertEqual(other.read_text(), "mine")

    def test_history_flag_and_unsafe_log(self):
        self.assertEqual(self.invoke("{}"), 0)
        log = self.dir / "run.events.jsonl"
        self.assertFalse(log.exists())
        self.assertEqual(self.invoke("{}", "--history"), 0)
        self.assertTrue(embedded(self.board.read_bytes())["events"])
        if sys.platform != "win32":
            self.assertEqual(log.stat().st_mode & 0o077, 0)
            log.unlink()
            os.symlink(self.dir / "elsewhere", log)
            self.assertEqual(self.invoke("{}", "--history"), 2)
            self.assertFalse((self.dir / "elsewhere").exists())

    def test_public_writes_no_file(self):
        self.assertEqual(self.invoke("{}", "--public"), 0)
        self.assertEqual(list(self.dir.iterdir()), [self.run_file])

    def test_index(self):
        attack = "<img src=x> __ROWS__"
        second, broken, index = (self.dir / n for n in ('b "q".json', "bad.json", "runs.html"))
        second.write_text(json.dumps({"title": attack, "loop": {
            "iteration": 1, "max_iterations": 2, "consecutive_stalls": 0, "max_stalls": 3, "status": "blocked"}}))
        broken.write_text("{")
        done = Path("examples/snapshot.json").read_text()
        self.assertEqual(self.invoke(done, str(second), str(broken), "--index", str(index)), 0)
        page = index.read_text(encoding="utf-8")
        self.assertNotIn("<img", page)
        self.assertEqual(page.count("&lt;img src=x&gt; __ROWS__"), 1)
        self.assertLess(page.index("Cannot read this run"), page.index("Halted"))
        self.assertLess(page.index("Halted"), page.index("Loop complete"))
        self.assertIn('href="b%20%22q%22.board.html"', page)
        self.assertTrue((self.dir / 'b "q".board.html').is_file())
        for args in ([str(second)], [str(self.run_file), "--index", str(index)],
                     [str(second), "--index", str(self.board)], [str(second), "--index", str(second)],
                     ["--index", str(index), "--watch"], ["--public", "--history"]):
            with self.subTest(args=args):
                self.assertEqual(self.invoke(done, *args), 2)
        self.assertEqual(broken.read_text(), "{")

    def wait_for(self, condition):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if condition():
                return
            time.sleep(0.05)
        self.fail("timed out")

    def test_resume_does_not_relaunch_or_duplicate_events(self):
        from tools import board
        self.run_file.write_text('{"run_id":"stable","title":"Test"}')
        log = self.run_file.with_suffix(".events.jsonl")
        for state in ("closed", "open", "unknown"):
            with self.subTest(state=state), patch.object(board, "open_board") as launch, \
                    patch.object(sys, "argv", ["board.py", str(self.run_file), "--resume", state]), \
                    patch.object(signal, "signal"), patch.object(time, "sleep", side_effect=KeyboardInterrupt):
                self.assertEqual(board.main(), 0)
                if state == "closed":
                    launch.assert_called_once_with(self.board)
                    original = log.read_bytes()
                else:
                    launch.assert_not_called()
                    self.assertEqual(log.read_bytes(), original)
                self.assertTrue(embedded(self.board.read_bytes())["resumable"])

    def test_board_url_is_exact_and_read_only(self):
        target = self.dir / "other folder" / "a#b.html"
        result = subprocess.run([sys.executable, "tools/board.py", str(self.run_file),
                                 "--board-url", "-o", str(target)], capture_output=True, text=True)
        self.assertEqual(result.stdout.strip(), target.resolve().as_uri())
        self.assertFalse(target.exists())

    def test_live_opens_once_after_render_and_keeps_history_without_browser(self):
        from tools import board
        self.run_file.write_text('{"title":"One"}')
        def unavailable(_):
            self.assertTrue(embedded(self.board.read_bytes())["live"])
            self.run_file.write_text('{"title":"Two"}')
            raise OSError("no desktop")

        with patch.object(sys, "argv", ["board.py", str(self.run_file), "--live"]), \
                patch.object(board, "open_board", side_effect=unavailable) as launch, \
                patch.object(time, "sleep", side_effect=[None, KeyboardInterrupt]), \
                patch.object(signal, "signal"), patch.object(sys, "stderr") as errors:
            board.main()
            launch.assert_called_once_with(self.board)
            self.assertIn("no desktop", str(errors.write.call_args_list))
        model = embedded(self.board.read_bytes())
        self.assertFalse(model["live"])
        self.assertEqual(model["title"], "Two")
        self.assertTrue(self.run_file.with_suffix(".events.jsonl").stat().st_size)

    def test_live_rejects_public_and_non_html_output(self):
        self.assertEqual(self.invoke("{}", "--live", "--public"), 2)
        self.assertEqual(self.invoke("{}", "--live", "-o", str(self.dir / "bad.command")), 2)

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
                second = subprocess.run([sys.executable, "tools/board.py", str(self.run_file),
                                         "--resume", "open"], capture_output=True, text=True, timeout=5)
                self.assertEqual(second.returncode, 0)
                self.assertIn("Already watching", second.stdout)
                self.assertTrue(board()["live"])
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
