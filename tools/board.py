"""Turn a run record into one offline HTML progress board. A view, not a gate."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
import time

try:
    from tools import check
except ImportError:  # Run as a script: tools/ itself is on the path.
    import check

TEMPLATE = Path(__file__).with_name("board.html")
PLACEHOLDER = "__BOARD_DATA__"
MARKER = b'content="software-factory-board"'
# "done" must match exactly, as in check.py. Anything unrecognized is shown as written.
ACTIVE_STATES = {"in_progress": "in_progress", "in progress": "in_progress",
                 "blocked": "blocked", "needs_correction": "needs_correction",
                 "needs correction": "needs_correction", "done": "done"}
UNSTARTED_STATES = ("", "ready", "waiting", "pending", "not_started", "not started")
REPORTED_STAGES = ("grill", "review")  # No checked fields exist for these.


def text(row, key):
    value = row.get(key)
    return value.strip() if type(value) is str else ""


def build_tasks(data):
    rows = data.get("assignments", [])
    planned = data.get("planned_tasks", [])
    done = {text(row, "id") for row in rows if row.get("state") == "done"}
    done -= {text(row, "id") for row in rows if row.get("state") != "done"}
    tasks, used = [], set()
    for i, row in enumerate(rows):
        task_id = text(row, "id")
        key = task_id or f"(no ID, row {i + 1})"
        if key in used:
            key = f"{key} (duplicate, row {i + 1})"
        used.add(key)
        deps = row.get("depends_on")
        wave = row.get("wave", 0)
        if deps is None:
            unmet = [text(r, "id") for r in rows
                     if r.get("wave", 0) < wave and r.get("state") != "done"]
        else:
            unmet = [dep for dep in deps if dep not in done]
        raw = text(row, "state")
        if raw in UNSTARTED_STATES:
            status = "waiting" if unmet else "ready"
        else:
            status = ACTIVE_STATES.get(raw, "unknown")
        tasks.append({"id": key, "title": text(row, "title"), "status": status, "state": raw,
                      "wave": wave, "owner": text(row, "owner"), "attempt": row.get("attempt"),
                      "paths": row.get("paths", []), "depends_on": deps or [],
                      "unmet": unmet if status == "waiting" else [], "note": text(row, "note"),
                      "planned": not planned or task_id in planned})
    for task_id in planned:
        if task_id not in used:
            used.add(task_id)
            tasks.append({"id": task_id, "title": "", "status": "not_assigned", "state": "",
                          "wave": 0, "owner": "", "attempt": None, "paths": [],
                          "depends_on": [], "unmet": [], "note": "", "planned": True})
    return tasks


def build_criteria(data):
    head = data.get("head")
    criteria, seen = [], set()
    for i, row in enumerate(data.get("criteria", [])):
        result = text(row, "result")
        if result == "passed":
            status = "passed" if head and row.get("head") == head else "stale"
        else:
            status = "failed" if result == "failed" else "unverified"
        cid = text(row, "id")
        seen.add(cid)
        criteria.append({"id": cid or f"(no ID, row {i + 1})", "title": text(row, "title"),
                         "task": text(row, "task"), "status": status, "result": result,
                         "head": text(row, "head"), "evidence": text(row, "evidence")})
    for cid in data.get("planned_criteria", []):
        if cid not in seen:
            seen.add(cid)
            criteria.append({"id": cid, "title": "", "task": "", "status": "unverified",
                             "result": "", "head": "", "evidence": ""})
    return criteria


def build_stages(data, tasks, criteria):
    """Derive each stage from recorded fields only. No data never reads as passed."""
    stages = []

    def add(name, status, note=""):
        stages.append({"name": name, "status": status, "note": note})

    reported = data.get("stages", {})
    if type(reported) is not dict:
        raise ValueError("run.stages must be an object")

    def add_reported(name):
        value = text(reported, name)
        if value:
            add(name, ACTIVE_STATES.get(value, "unknown"),
                "Reported, not checked")

    def add_evidence(name, checker, *, extra=""):
        record = data.get(name if name == "proof" else "verification")
        if record is None:
            return add(name, "not_recorded")
        problems = []
        checker(data, problems, required=True)
        if record.get("head") != data.get("head"):
            return add(name, "stale", "Covers a different revision.")
        if record.get("e2e_status") == "failed":
            return add(name, "blocked", "The end-to-end check failed.")
        problems += [extra] if extra else []
        add(name, "in_progress" if problems else "done", " · ".join(problems))

    add_reported("grill")
    design, approval = data.get("design", {}), data.get("approval", {})
    if not design:
        add("design", "not_recorded")
    elif (approval.get("approved") is True and text(design, "revision")
          and approval.get("revision") == design.get("revision")):
        add("design", "done", f"{design['revision']} approved by {text(approval, 'by') or 'unknown'}")
    else:
        add("design", "in_progress", "The current design revision is not approved.")

    if data.get("planned_tasks") and data.get("planned_criteria"):
        add("plan", "done", f"{len(data['planned_tasks'])} tasks, "
                            f"{len(data['planned_criteria'])} criteria")
    elif tasks or criteria:
        add("plan", "in_progress", "The planned task and criterion lists are not both recorded.")
    else:
        add("plan", "not_recorded")

    states = [task["status"] for task in tasks]
    if not states:
        add("build", "not_recorded")
    else:
        note = f"{states.count('done')} of {len(states)} tasks done"
        if set(states) == {"done"}:
            add("build", "done", note)
        elif "blocked" in states:
            add("build", "blocked", f"{note}, {states.count('blocked')} blocked")
        elif set(states) <= {"ready", "waiting", "not_assigned"}:
            add("build", "waiting", note)
        else:
            add("build", "in_progress", note)

    open_criteria = sum(c["status"] != "passed" for c in criteria)
    add_evidence("verify", check.check_verification, extra=(
        f"{open_criteria} criteria not passed" if open_criteria else
        "" if criteria else "no criteria recorded"))
    add_evidence("proof", check.check_proof)
    add_reported("review")

    scope, pr = data.get("scope"), data.get("pr")
    merge_blocks = check.check_merge(data) if pr is not None else ["run.pr missing"]
    state = text(pr or {}, "state")
    if state == "merged":
        add("pr", "done", "Merged")
    elif scope == "local":
        add("pr", "out_of_scope", "Local only")
    elif pr is None:
        add("pr", "not_recorded")
    elif state == "open":
        draft = pr.get("draft")
        add("pr", "done" if draft is False or scope == "draft" else "in_progress",
            "Ready for review" if draft is False else "Draft")
    else:
        add("pr", "unknown", f"State {state!r}" if state else "No PR state recorded")
    if state == "merged":
        add("merge", "done")
    elif scope in ("local", "draft", "ready"):
        add("merge", "out_of_scope", f"The run stops earlier ({scope}).")
    elif pr is None:
        add("merge", "not_recorded")
    else:
        add("merge", "waiting" if merge_blocks else "ready",
            f"{len(merge_blocks)} merge checks open" if merge_blocks
            else "Record consistent. Recheck live rules and authority first.")
    return stages


def build_model(data):
    reasons, halts = check.check_loop(data)  # Also rejects mistyped fields.
    tasks = build_tasks(data)
    criteria = build_criteria(data)
    loop = data.get("loop", {})
    return {
        "title": text(data, "title") or "Software Factory run",
        "scope": text(data, "scope"), "base": text(data, "base"), "head": text(data, "head"),
        "updated": text(data, "updated_at"),
        "verdict": "halted" if halts else "in_progress" if reasons else "complete",
        "halts": halts, "reasons": reasons,
        "loop": {k: loop.get(k) for k in ("iteration", "max_iterations", "consecutive_stalls",
                                         "max_stalls", "status")},
        "stages": build_stages(data, tasks, criteria), "tasks": tasks, "criteria": criteria,
    }


def render(raw, *, fallback_time="", live=False):
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=check.unique_object,
                      parse_constant=check.reject_constant)
    model = build_model(data)
    model["updated"] = model["updated"] or fallback_time
    model["live"] = live
    payload = json.dumps(model, sort_keys=True)  # ASCII output also escapes U+2028/2029.
    for char in "<>&":
        payload = payload.replace(char, f"\\u{ord(char):04x}")
    return TEMPLATE.read_text(encoding="utf-8").replace(PLACEHOLDER, payload).encode("utf-8")


def check_output(source, output):
    if output.is_symlink():
        raise ValueError(f"refusing to write through a link: {output}")
    if output.exists():
        if not output.is_file() or output.samefile(source):
            raise ValueError(f"refusing to replace {output}")
        with output.open("rb") as existing:
            if MARKER not in existing.read(1024):
                raise ValueError(f"refusing to replace a file that is not a board: {output}")


def write_board(source, output, *, live=False, raw=None):
    raw = source.read_bytes() if raw is None else raw
    modified = datetime.fromtimestamp(source.stat().st_mtime, timezone.utc)
    page = render(raw, fallback_time=modified.strftime("%Y-%m-%dT%H:%M:%SZ"), live=live)
    check_output(source, output)
    # A private temporary file plus rename: a browser never loads half a page.
    handle, temp = tempfile.mkstemp(dir=output.parent, prefix=".board-")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(page)
        os.replace(temp, output)
    except BaseException:
        os.unlink(temp)
        raise


def watch(source, output, interval=1.0):
    last = source.read_bytes()
    write_board(source, output, live=True, raw=last)
    good = last
    print(f"Watching {source}. Open {output}. Press Ctrl-C to stop.", flush=True)
    warned = None
    try:
        while True:
            time.sleep(interval)
            try:
                raw = source.read_bytes()
                if raw == last:
                    warned = None
                    continue
                last = raw
                write_board(source, output, live=True, raw=raw)
                good, warned = raw, None
                print("Board updated.", flush=True)
            except (ValueError, OSError, RecursionError) as error:
                if str(error) != warned:
                    warned = str(error)
                    print(f"Kept the last good board: {error}", file=sys.stderr, flush=True)
    except KeyboardInterrupt:
        if source.exists():
            write_board(source, output, raw=good)
        print("Stopped. The board no longer refreshes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("-o", "--output", type=Path,
                        help="default: <snapshot name>.board.html beside the snapshot")
    parser.add_argument("--watch", action="store_true", help="rebuild when the snapshot changes")
    args = parser.parse_args()
    output = args.output or args.snapshot.with_suffix(".board.html")
    try:
        if args.watch:
            signal.signal(signal.SIGTERM, signal.default_int_handler)
            watch(args.snapshot, output)
        else:
            write_board(args.snapshot, output)
            print(f"Board written to {output}. Private run record: redact before sharing.")
    except (ValueError, OSError, RecursionError) as error:
        print(f"Board not written: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
