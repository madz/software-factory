"""Turn a run record into one offline HTML progress board. A view, not a gate."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote

if __package__:
    from . import check
else:
    # An installed skill folder must stay unchanged, or updates see a local edit.
    sys.dont_write_bytecode = True
    import check

TEMPLATE = Path(__file__).with_name("board.html")
PLACEHOLDER = "__BOARD_DATA__"
MARKER = b'content="software-factory-board"'
# "done" must match exactly, as in check.py. Anything unrecognized is shown as written.
ACTIVE_STATES = {"in_progress": "in_progress", "in progress": "in_progress",
                 "blocked": "blocked", "needs_correction": "needs_correction",
                 "needs correction": "needs_correction", "done": "done"}
UNSTARTED_STATES = ("", "ready", "waiting", "pending", "not_started", "not started")
LABELS = {
    "done": "Done", "passed": "Passed", "complete": "Loop complete", "in_progress": "In progress",
    "ready": "Ready", "waiting": "Waiting", "blocked": "Blocked", "failed": "Failed",
    "halted": "Halted", "needs_correction": "Needs correction", "stale": "Out of date",
    "unverified": "Not verified", "not_assigned": "Not assigned", "not_recorded": "Not recorded",
    "out_of_scope": "Not in scope", "unknown": "Unknown state",
}
EVENT_KINDS = ("task", "attempt", "criterion", "stage", "loop")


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

    grill = data.get("grill")
    if grill is None:
        add("grill", "not_recorded")
    else:
        settled = {"agreed": "Decisions agreed", "skipped": "Skipped"}.get(text(grill, "status"))
        add("grill", "done" if settled else "in_progress", settled or "Decisions are still open")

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
    review = data.get("review")
    if review is None:
        add("review", "not_recorded")
    elif review.get("head") != data.get("head"):
        add("review", "stale", "Covers a different revision.")
    else:
        problems = []
        known = {text(row, "id") for row in data.get("assignments", [])}
        check.check_review(data, known | set(data.get("planned_tasks", [])), problems, required=True)
        still_open = sum(row.get("severity") != "minor" and row.get("status") != "resolved"
                         for row in review.get("findings", []))
        kind = "Independent review" if review.get("independent") is True else "Self-review"
        if text(review, "verdict") == "changes_requested" or still_open:
            add("review", "needs_correction", f"{kind}, open blocking findings: {still_open}")
        else:
            add("review", "in_progress" if problems else "done", kind)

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
    findings = [{"id": text(row, "id"), "severity": text(row, "severity"),
                 "status": text(row, "status"), "task": text(row, "task"),
                 "summary": text(row, "summary")}
                for row in data.get("review", {}).get("findings", [])]
    blockers = [{key: text(row, key) for key in ("id", "task", "reason", "owner", "status")}
                for row in data.get("blockers", [])]
    return {
        "title": text(data, "title") or "Software Factory run",
        "run_id": text(data, "run_id") or text(data, "title"),
        "explicit_run_id": bool(text(data, "run_id")),
        "labels": LABELS, "findings": findings, "blockers": blockers,
        "scope": text(data, "scope"), "base": text(data, "base"), "head": text(data, "head"),
        "updated": text(data, "updated_at"),
        "verdict": "halted" if halts else "in_progress" if reasons else "complete",
        "halts": halts, "reasons": reasons,
        "loop": {k: loop.get(k) for k in ("iteration", "max_iterations", "consecutive_stalls",
                                         "max_stalls", "status")},
        "stages": build_stages(data, tasks, criteria), "tasks": tasks, "criteria": criteria,
    }


def parse(raw, fallback_time=""):
    model = build_model(json.loads(raw.decode("utf-8"), object_pairs_hook=check.unique_object,
                                   parse_constant=check.reject_constant))
    model["updated"] = model["updated"] or fallback_time
    return model


def render(model, *, events=(), damaged=0, live=False, resumable=False):
    model = {**model, "events": list(events), "damaged_events": damaged, "live": live, "resumable": resumable}
    payload = json.dumps(model, sort_keys=True)  # ASCII output also escapes U+2028/2029.
    for char in "<>&":
        payload = payload.replace(char, f"\\u{ord(char):04x}")
    return TEMPLATE.read_text(encoding="utf-8").replace(PLACEHOLDER, payload).encode("utf-8")


def read_events(path, run_id):
    """Return this run's events and the number of damaged lines. Never edits the log."""
    events, damaged = [], 0
    if not path.exists():
        return events, damaged
    for line in path.read_bytes().splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line.decode("utf-8"), object_pairs_hook=check.unique_object,
                             parse_constant=check.reject_constant)
            if (type(row) is not dict or row.get("kind") not in EVENT_KINDS
                    or type(row.get("id")) is not str or type(row.get("run")) is not str
                    or type(row.get("to")) not in (str, int, type(None))):
                raise ValueError("not an event")
            if datetime.fromisoformat(row["at"].replace("Z", "+00:00")).tzinfo is None:
                raise ValueError("time has no zone")
        except (ValueError, KeyError, AttributeError, RecursionError):
            damaged += 1
            continue
        if row["run"] == run_id:
            events.append({key: row.get(key) for key in ("at", "kind", "id", "from", "to", "head")})
    return events, damaged


def current_state(model):
    state = {("task", row["id"]): row["status"] for row in model["tasks"]}
    state.update({("attempt", row["id"]): row["attempt"] for row in model["tasks"] if row["attempt"]})
    state.update({("criterion", row["id"]): row["status"] for row in model["criteria"]})
    state.update({("stage", row["name"]): row["status"] for row in model["stages"]})
    state.update({("loop", key): model["loop"][key] for key in ("iteration", "consecutive_stalls", "status")
                  if model["loop"][key] is not None})
    return state


def append_history(path, model, now=None):
    """Append what changed since the last event. Old lines are never rewritten."""
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"refusing to write history to {path}")
    before = {(row["kind"], row["id"]): row["to"] for row in read_events(path, model["run_id"])[0]}
    after = current_state(model)
    at = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [json.dumps({"at": at, "run": model["run_id"], "kind": kind, "id": name,
                         "from": before.get((kind, name)), "to": after.get((kind, name)),
                         "head": model["head"]})
             for kind, name in dict.fromkeys((*before, *after))
             if before.get((kind, name)) != after.get((kind, name))]
    if not lines:
        return
    # A crash can leave the last line unfinished. Start on a new line, so it damages only itself.
    unfinished = path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n")
    payload = ("\n" if unfinished else "") + "\n".join(lines) + "\n"
    handle = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    with os.fdopen(handle, "ab") as log:
        log.write(payload.encode("utf-8"))


def public_summary(model):
    """Markdown with statuses and counts only. Built from an allowlist, not by redaction."""
    names = {}
    for i, row in enumerate(model["tasks"], 1):
        names[row["id"]] = row["id"] if re.fullmatch(r"[A-Za-z][0-9]{1,4}", row["id"]) else f"Task {i}"
    nodes = {task_id: f"n{i}" for i, task_id in enumerate(names)}
    tones = {"done": "good", "blocked": "bad", "needs_correction": "bad", "in_progress": "active"}
    passed = sum(row["status"] == "passed" for row in model["criteria"])
    done = sum(row["status"] == "done" for row in model["tasks"])
    lines = [f"**Run status: {LABELS[model['verdict']]}** · {done} of {len(model['tasks'])} tasks done · "
             f"{passed} of {len(model['criteria'])} criteria passed", "",
             "| Stage | Status |", "| --- | --- |"]
    lines += [f"| {stage_name(row['name'])} | {LABELS[row['status']]} |" for row in model["stages"]]
    if nodes:
        lines += ["", "```mermaid", "flowchart LR", "    accTitle: Task progress",
                  "    accDescr: Each task with its status. Arrows point from a task to the work it unblocks."]
        for row in model["tasks"]:
            tone = tones.get(row["status"], "quiet")
            lines.append(f"    {nodes[row['id']]}[\"{names[row['id']]} · {LABELS[row['status']]}\"]:::{tone}")
        lines += [f"    {nodes[dep]} --> {nodes[row['id']]}" for row in model["tasks"]
                  for dep in dict.fromkeys(row["depends_on"]) if dep in nodes]
        lines += ["    classDef good fill:#dcfce7,stroke:#15803d,color:#14532d",
                  "    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#7f1d1d",
                  "    classDef active fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a",
                  "    classDef quiet fill:#f1f5f9,stroke:#64748b,color:#334155", "```"]
    return "\n".join(lines) + "\n"


def stage_name(name):
    return "PR" if name == "pr" else name.capitalize()


def check_output(source, output):
    if output.is_symlink():
        raise ValueError(f"refusing to write through a link: {output}")
    if output.exists():
        if not output.is_file() or output.samefile(source):
            raise ValueError(f"refusing to replace {output}")
        with output.open("rb") as existing:
            if MARKER not in existing.read(1024):
                raise ValueError(f"refusing to replace a file that is not a board: {output}")


def replace_file(output, page):
    # A private temporary file plus rename: a browser never loads half a page.
    handle, temp = tempfile.mkstemp(dir=output.parent, prefix=".board-")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(page)
        os.replace(temp, output)
    except BaseException:
        os.unlink(temp)
        raise


def load(source, raw=None):
    raw = source.read_bytes() if raw is None else raw
    modified = datetime.fromtimestamp(source.stat().st_mtime, timezone.utc)
    return parse(raw, modified.strftime("%Y-%m-%dT%H:%M:%SZ"))


def write_board(source, output, *, live=False, raw=None, history=False, resumable=False):
    model = load(source, raw)
    check_output(source, output)
    log = source.with_suffix(".events.jsonl")
    if history:
        append_history(log, model)
    events, damaged = read_events(log, model["run_id"])
    replace_file(output, render(model, events=events, damaged=damaged, live=live, resumable=resumable))
    return model


INDEX = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="generator" content="software-factory-board">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Software Factory runs</title>
<style>
  :root { color-scheme:light dark; --bg:#f8fafc; --card:#fff; --text:#0f172a; --muted:#526077; --border:#cbd5e1; --accent:#1d5fb8; --bad:#b42324; --good:#0b7a1c; }
  @media (prefers-color-scheme:dark) { :root { --bg:#0b1220; --card:#131c2e; --text:#e8edf5; --muted:#a3b1c6; --border:#33415a; --accent:#8fc1ff; --bad:#ff9b9b; --good:#6fdc80; } }
  * { box-sizing:border-box; }
  body { margin:0; font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); }
  main { max-width:1100px; margin:0 auto; padding:24px 20px 48px; }
  h1 { font-size:22px; margin:0 0 4px; } p { color:var(--muted); margin:0 0 16px; }
  table { width:100%; border-collapse:collapse; background:var(--card); border:1px solid var(--border); }
  th, td { text-align:left; vertical-align:top; padding:12px; border-bottom:1px solid var(--border); overflow-wrap:anywhere; }
  th { font-size:13px; color:var(--muted); } a { color:var(--accent); font-weight:600; }
  :focus-visible { outline:3px solid var(--accent); outline-offset:2px; }
  .bad { color:var(--bad); font-weight:600; } .good { color:var(--good); font-weight:600; }
  @media (max-width:640px) { main { padding:16px 12px; } table, tbody, tr, td { display:block; } thead { display:none; }
    tr { border-bottom:1px solid var(--border); padding:8px 0; } td { border:0; padding:3px 12px; }
    td[data-label]::before { content:attr(data-label) ": "; color:var(--muted); } }
</style>
</head>
<body><main>
<h1>Software Factory runs</h1>
<p>__SUMMARY__ Runs that need attention are first. Private run records. Redact before you share.</p>
<table><thead><tr><th scope="col">Run</th><th scope="col">Status</th><th scope="col">Stage</th><th scope="col">Tasks done</th><th scope="col">Criteria passed</th><th scope="col">Updated</th></tr></thead>
<tbody>
__ROWS__
</tbody></table>
</main></body></html>
"""


def index_row(model, link):
    stuck = (sum(row["status"] in ("blocked", "needs_correction") for row in model["tasks"])
             + sum(row["status"] != "resolved" for row in model["blockers"]))
    open_stages = [row for row in model["stages"]
                   if row["status"] not in ("done", "out_of_scope", "not_recorded")]
    unrecorded = [row for row in model["stages"] if row["status"] == "not_recorded"]
    stage = (open_stages or unrecorded or model["stages"][-1:])[0]
    status, tone = LABELS[model["verdict"]], ""
    if model["verdict"] == "halted":
        rank, status, tone = 1, f"✕ {status}", "bad"
    elif stuck:
        rank, status, tone = 2, "! Needs attention", "bad"
    elif model["verdict"] == "complete":
        rank, status, tone = 4, f"✓ {status}", "good"
    else:
        rank = 3
    done = sum(row["status"] == "done" for row in model["tasks"])
    passed = sum(row["status"] == "passed" for row in model["criteria"])
    cells = (("Stage", f"{stage_name(stage['name'])} · {LABELS[stage['status']]}"),
             ("Tasks done", f"{done} of {len(model['tasks'])}"),
             ("Criteria passed", f"{passed} of {len(model['criteria'])}"),
             ("Updated", model["updated"].replace("T", " ").replace("Z", " UTC")))
    return rank, (f'<tr><td><a href="{escape(link)}">{escape(model["title"])}</a></td>'
                  f'<td class="{tone}">{escape(status)}</td>'
                  + "".join(f'<td data-label="{name}">{escape(value)}</td>' for name, value in cells)
                  + "</tr>")


def write_index(sources, index, *, history=False):
    outputs = [source.with_suffix(".board.html") for source in sources]
    targets = [path.resolve() for path in (*outputs, index)]
    if len(set(targets)) != len(targets):
        raise ValueError("each run and the index need a different output file")
    for source in sources:
        if source.exists():
            check_output(source, index)
    rows, errors = [], 0
    for source, output in zip(sources, outputs):
        try:
            model = write_board(source, output, history=history)
            link = quote(Path(os.path.relpath(output, index.parent)).as_posix())
            rows.append(index_row(model, link))
        except (ValueError, OSError, RecursionError) as error:
            errors += 1
            print(f"Cannot read {source}: {error}", file=sys.stderr)
            rows.append((0, f'<tr><td>{escape(source.name)}</td><td class="bad">✕ Cannot read this run</td>'
                            f'<td colspan="4">{escape(str(error))}</td></tr>'))
    rows.sort(key=lambda row: row[0])
    summary = f"Runs: {len(sources)}." + (f" Cannot be read: {errors}." if errors else "")
    # Insert the rows last: run text must never act as a placeholder.
    page = INDEX.replace("__SUMMARY__", summary).replace("__ROWS__", "\n".join(row for _, row in rows))
    replace_file(index, page.encode("utf-8", "backslashreplace"))


def open_board(output):
    path = str(output.resolve())
    if sys.platform == "win32":
        os.startfile(path)
    else:
        opener = "/usr/bin/open" if sys.platform == "darwin" else "xdg-open"
        subprocess.run([opener, path], check=True, timeout=10)


@contextmanager
def watcher_slot(source):
    # Keep a stable inode even when the ledger is replaced atomically. The OS
    # releases the advisory lock on exit, including after an interrupted run.
    path = source.resolve().with_suffix(".watch.lock")
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"invalid watcher lock: {path}")
    with path.open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError):
            yield False
        else:
            yield True


def try_open(output):
    try:
        open_board(output)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Could not open browser: {error}. Open {output} manually.", file=sys.stderr)


def watch(source, output, interval=1.0, history=False, launch=False):
    last = source.read_bytes()
    write_board(source, output, live=True, raw=last, history=history)
    good = last
    print(f"Watching {source}. Open {output}. Press Ctrl-C to stop.", flush=True)
    warned = None
    try:
        if launch:
            try_open(output)
        while True:
            time.sleep(interval)
            try:
                raw = source.read_bytes()
                if raw == last:
                    warned = None
                    continue
                last = raw
                write_board(source, output, live=True, raw=raw, history=history)
                good, warned = raw, None
                print("Board updated.", flush=True)
            except (ValueError, OSError, RecursionError) as error:
                if str(error) != warned:
                    warned = str(error)
                    print(f"Kept the last good board: {error}", file=sys.stderr, flush=True)
    except KeyboardInterrupt:
        if source.exists():
            write_board(source, output, raw=good, resumable=True)
        print("Stopped watching. History preserved.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, nargs="+")
    parser.add_argument("-o", "--output", type=Path,
                        help="default: <snapshot name>.board.html beside the snapshot")
    parser.add_argument("--history", action="store_true",
                        help="append changes to <snapshot name>.events.jsonl for the timeline")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--board-url", action="store_true", help="print the exact local board URL only")
    mode.add_argument("--resume", choices=("open", "closed", "unknown"),
                      help="watch with history using the host's tab check. Only closed opens a tab")
    mode.add_argument("--live", action="store_true",
                      help="watch with history and open the board once in the default browser")
    mode.add_argument("--watch", action="store_true", help="rebuild when the snapshot changes")
    mode.add_argument("--public", action="store_true",
                      help="print a Markdown summary without private details; write no file")
    mode.add_argument("--index", type=Path, metavar="HTML", help="also write one page that lists every run")
    args = parser.parse_args()
    if len(args.snapshot) > 1 and not args.index:
        parser.error("use --index for more than one run")
    if args.output and (args.index or args.public):
        parser.error("--output works with a single board only")
    if args.public and args.history:
        parser.error("--public writes no files, so it cannot record history")
    source = args.snapshot[0]
    output = args.output or source.with_suffix(".board.html")
    if (args.live or args.resume) and output.suffix.lower() != ".html":
        parser.error("--live and --resume require an .html output")
    try:
        if args.board_url:
            print(output.resolve().as_uri())
        elif args.public:
            sys.stdout.buffer.write(public_summary(load(source)).encode("utf-8"))
        elif args.index:
            write_index(args.snapshot, args.index, history=args.history)
            print(f"Index written to {args.index}. Private run records: redact before sharing.")
        elif args.watch or args.live or args.resume:
            with watcher_slot(source) as acquired:
                if not acquired:
                    print(f"Already watching {source}. Reuse the existing watcher.")
                    if args.resume == "closed" and output.exists():
                        check_output(source, output)
                        try_open(output)
                    return 0
                signal.signal(signal.SIGTERM, signal.default_int_handler)
                watch(source, output, history=args.history or args.live or bool(args.resume),
                      launch=args.live or args.resume == "closed")
        else:
            write_board(source, output, history=args.history)
            print(f"Board written to {output}. Private run record: redact before sharing.")
    except (ValueError, OSError, RecursionError) as error:
        print(f"Board not written: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
