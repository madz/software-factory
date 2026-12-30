"""Offline consistency checks. A passing snapshot cannot authorize a merge."""
import argparse
import json
from pathlib import Path
import re
import sys


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("nonstandard JSON number")


def fields(obj, location, errors, **required):
    """Reject mistyped values. Missing fields block rather than defaulting to safe."""
    if type(obj) is not dict:
        raise ValueError(f"{location} must be an object")
    for name, kind in required.items():
        if name not in obj:
            errors.append(f"{location}.{name} missing")
        elif type(obj[name]) is not kind:
            raise ValueError(f"{location}.{name} must be {kind.__name__}")
        elif kind is str and not obj[name].strip():
            errors.append(f"{location}.{name} empty")


def names(values, location, errors):
    if not all(type(item) is str for item in values):
        raise ValueError(f"{location} must contain strings")
    if any(not item.strip() or item != item.strip() for item in values):
        errors.append(f"{location} contains an empty or padded name")
    if len(set(values)) != len(values):
        errors.append(f"{location} contains duplicates")


def check_assignments(rows, errors):
    tasks = {}
    writers = {}
    deps = {}
    if not rows:
        errors.append("no assignments")
    for i, row in enumerate(rows):
        tag = f"assignments[{i}]"
        fields(row, tag, errors, id=str, owner=str, paths=list, attempt=int, wave=int, state=str)
        task = row.get("id")
        if task in tasks:
            errors.append(f"{tag} duplicate ID")
        wave = row.get("wave", 0)
        tasks[task] = (wave, row.get("state"))
        if row.get("state") != "done" or row.get("attempt") not in (1, 2):
            errors.append(f"{tag} ({task}) incomplete or retry limit exceeded")
        paths = row.get("paths", [])
        if wave < 1 or not paths:
            errors.append(f"{tag} needs a positive wave and owned paths")
        names(paths, tag, errors)
        if "depends_on" in row:
            if type(row["depends_on"]) is not list:
                raise ValueError(f"{tag}.depends_on must be list")
            names(row["depends_on"], f"{tag}.depends_on", errors)
            deps[task] = row["depends_on"]
        active = writers.setdefault(wave, {})
        for path in paths:
            parts = tuple(path.casefold().split("/"))
            if any(part in ("", ".", "..") for part in parts) or re.search(r"[\\:*?\[\]]", path):
                errors.append(f"{tag} use literal repository-relative paths")
                continue
            for prior, owner in active.items():
                length = min(len(parts), len(prior))
                if parts[:length] == prior[:length] and owner != task:
                    errors.append(f"{tag} overlapping assignment in wave {wave}")
            active[parts] = task
    check_dag(tasks, deps, errors)
    return tasks


def check_dag(tasks, deps, errors):
    for task, prereqs in deps.items():
        task_wave = tasks[task][0]
        for dep in prereqs:
            if dep == task or dep not in tasks:
                errors.append(f"task {task!r} has invalid dependency {dep!r}")
            elif tasks[dep][0] >= task_wave:
                errors.append(f"task {task!r} wave {task_wave} must follow dependency {dep!r} wave {tasks[dep][0]}")
    color = {}
    for node in deps:
        if color.get(node, 0) != 0:
            continue
        stack = [(node, 0)]
        while stack:
            current, index = stack[-1]
            if index == 0:
                color[current] = 1
            neighbors = [d for d in deps.get(current, []) if d in tasks]
            if index < len(neighbors):
                stack[-1] = (current, index + 1)
                nxt = neighbors[index]
                if color.get(nxt, 0) == 1:
                    errors.append(f"dependency cycle involving {nxt!r}")
                    break
                if color.get(nxt, 0) == 0:
                    stack.append((nxt, 0))
            else:
                color[current] = 2
                stack.pop()


def check_planned(data, tasks, passed_criteria, errors, *, required):
    for field_name, label, observed in (
        ("planned_tasks", "planned task", {t for t, (_, st) in tasks.items() if st == "done"}),
        ("planned_criteria", "planned criterion", passed_criteria),
    ):
        if field_name not in data:
            if required:
                errors.append(f"run.{field_name} missing")
            continue
        items = data[field_name]
        if type(items) is not list:
            raise ValueError(f"run.{field_name} must be list")
        if not items:
            errors.append(f"run.{field_name} empty")
            continue
        names(items, f"run.{field_name}", errors)
        for item in items:
            if item not in observed:
                errors.append(f"{label} {item!r} missing or unverified")


def check_verification(data, errors, *, required):
    if "verification" not in data:
        if required:
            errors.append("run.verification missing")
        return
    v = data["verification"]
    fields(v, "verification", errors, stack=str, head=str, backend_isolated=bool,
           seeded=bool, e2e_status=str, teardown_confirmed=bool, evidence=str)
    if v.get("head") != data.get("head"):
        errors.append("verification covers a different revision")
    if "diff_fingerprint" in data:
        fp = data["diff_fingerprint"]
        if type(fp) is not str or not fp.strip():
            raise ValueError("run.diff_fingerprint must be a non-empty string")
        if v.get("diff_fingerprint") != fp:
            errors.append("verification.diff_fingerprint differs from local working tree")
    if v.get("backend_isolated") is not True:
        errors.append("verification.backend_isolated must be true")
    if v.get("seeded") is not True:
        errors.append("verification.seeded must be true")
    if v.get("e2e_status") != "passed":
        errors.append(f"verification.e2e_status is {v.get('e2e_status')!r}, expected 'passed'")
    if v.get("teardown_confirmed") is not True:
        errors.append("verification.teardown_confirmed must be true")
    if "execution_surface" in v:
        surface = v["execution_surface"]
        valid_surfaces = ("localhost_browser", "phone_emulator", "phone_simulator",
                          "desktop_app", "cli_runtime")
        if type(surface) is not str:
            raise ValueError("verification.execution_surface must be str")
        if surface not in valid_surfaces:
            errors.append(
                f"verification.execution_surface must be one of {', '.join(valid_surfaces)}"
            )
    if "backend_target" in v:
        target = v["backend_target"]
        valid_targets = ("local_emulator", "local_server", "authorized_staging")
        if type(target) is not str:
            raise ValueError("verification.backend_target must be str")
        if target not in valid_targets:
            errors.append(
                f"verification.backend_target must be one of {', '.join(valid_targets)}"
            )


def check_proof(data, errors, *, required):
    if "proof" not in data:
        if required:
            errors.append("run.proof missing")
        return
    p = data["proof"]
    fields(p, "proof", errors, report=str, head=str, self_contained=bool,
           redacted=bool, shared_chat=bool, issue_status=str)
    if p.get("head") != data.get("head"):
        errors.append("proof covers a different revision")
    if "diff_fingerprint" in data:
        fp = data["diff_fingerprint"]
        if type(fp) is not str or not fp.strip():
            raise ValueError("run.diff_fingerprint must be a non-empty string")
        if p.get("diff_fingerprint") != fp:
            errors.append("proof.diff_fingerprint differs from local working tree")
    if p.get("self_contained") is not True:
        errors.append("proof.self_contained must be true")
    if p.get("redacted") is not True:
        errors.append("proof.redacted must be true")
    if p.get("shared_chat") is not True:
        errors.append("proof.shared_chat must be true")
    issue_status = p.get("issue_status")
    valid_issue_statuses = ("posted", "local_only", "pending_draft", "opted_out")
    if issue_status not in valid_issue_statuses:
        errors.append(f"proof.issue_status must be one of {', '.join(valid_issue_statuses)}")
    elif data.get("scope") == "local" and issue_status == "posted":
        errors.append("local scope cannot post proof to GitHub issue")
    elif data.get("scope") in ("draft", "ready", "full") and issue_status == "local_only":
        errors.append("non-local scope must use posted, pending_draft or opted_out for proof.issue_status")


def one_of(row, key, allowed, location, errors):
    if key in row and row[key] not in allowed:
        errors.append(f"{location}.{key} must be one of {', '.join(allowed)}")


def known_task(row, location, tasks, errors):
    """An optional link to a task must name a recorded or planned one."""
    if "task" not in row:
        return
    if type(row["task"]) is not str:
        raise ValueError(f"{location}.task must be str")
    if row["task"] not in tasks:
        errors.append(f"{location} names unknown task {row['task']!r}")


def check_grill(data, errors):
    if "grill" not in data:
        return
    grill = data["grill"]
    fields(grill, "grill", errors, status=str, reference=str)
    one_of(grill, "status", ("in_progress", "agreed", "skipped"), "grill", errors)
    if grill.get("status") == "in_progress":
        errors.append("grill decisions are not agreed")


def check_review(data, tasks, errors, *, required):
    if "review" not in data:
        if required:
            errors.append("run.review missing")
        return
    review = data["review"]
    fields(review, "review", errors, head=str, reviewer=str, independent=bool,
           verdict=str, findings=list)
    if review.get("head") != data.get("head"):
        errors.append("review covers a different revision")
    if "diff_fingerprint" in data and review.get("diff_fingerprint") != data["diff_fingerprint"]:
        errors.append("review.diff_fingerprint differs from local working tree")
    one_of(review, "verdict", ("in_progress", "changes_requested", "passed"), "review", errors)
    if review.get("verdict") != "passed":
        errors.append(f"review.verdict is {review.get('verdict')!r}, expected 'passed'")
    ids = []
    for i, row in enumerate(review.get("findings", [])):
        tag = f"review.findings[{i}]"
        fields(row, tag, errors, id=str, severity=str, status=str, summary=str)
        ids.append(row.get("id", ""))
        one_of(row, "severity", ("blocking", "minor"), tag, errors)
        one_of(row, "status", ("open", "resolved", "accepted"), tag, errors)
        known_task(row, tag, tasks, errors)
        # A blocking finding needs a fix. Only a minor one can be accepted or left open.
        if row.get("severity") != "minor" and row.get("status") != "resolved":
            errors.append(f"{tag} ({row.get('id')}) blocking finding unresolved")
    names(ids, "review.findings", errors)


def check_blockers(data, tasks, errors):
    if "blockers" not in data:
        return
    if type(data["blockers"]) is not list:
        raise ValueError("run.blockers must be list")
    ids = []
    for i, row in enumerate(data["blockers"]):
        tag = f"blockers[{i}]"
        fields(row, tag, errors, id=str, reason=str, owner=str, status=str)
        ids.append(row.get("id", ""))
        one_of(row, "status", ("open", "resolved"), tag, errors)
        known_task(row, tag, tasks, errors)
        if row.get("status") != "resolved":
            errors.append(f"{tag} ({row.get('id')}) blocker unresolved")
    names(ids, "blockers", errors)


def check_loop_state(data, errors, halts, *, required):
    if "loop" not in data:
        if required:
            errors.append("run.loop missing")
        return
    loop = data["loop"]
    fields(loop, "loop", errors, iteration=int, max_iterations=int,
           consecutive_stalls=int, max_stalls=int, status=str)
    status = loop.get("status")
    valid_statuses = ("in_progress", "complete", "blocked", "handoff_emitted", "authorized_stop")
    if status not in valid_statuses:
        errors.append(f"loop.status must be one of {', '.join(valid_statuses)}")
    iteration = loop.get("iteration", 0)
    max_iterations = loop.get("max_iterations", 0)
    stalls = loop.get("consecutive_stalls", -1)
    max_stalls = loop.get("max_stalls", 0)
    if iteration < 1 or max_iterations < 1 or stalls < 0 or max_stalls < 1:
        errors.append("loop counters must be valid non-negative bounds")
        return
    if status in ("blocked", "handoff_emitted", "authorized_stop"):
        halts.append(f"loop halted: status is {status}")
    if stalls >= max_stalls:
        halts.append(f"loop halted: stall circuit breaker tripped ({stalls}/{max_stalls})")
    if iteration > max_iterations or (status != "complete" and iteration >= max_iterations):
        halts.append(f"loop halted: iteration cap reached ({iteration}/{max_iterations})")
    if status == "in_progress":
        errors.append("loop.status is still in_progress")


def _check_run_core(data: dict, *, strict_loop: bool) -> tuple[list[str], list[str]]:
    errors, halts = [], []
    fields(data, "run", errors, scope=str, head=str, base=str, design=dict,
           approval=dict, assignments=list, criteria=list)
    if data.get("scope") not in ("local", "draft", "ready", "full"):
        errors.append("unknown scope")
    for key in ("base", "head"):
        if not re.fullmatch(r"[a-f0-9]{40}", data.get(key, "")):
            errors.append(f"{key} must be a full GitHub commit ID")
    design = data.get("design", {})
    approval = data.get("approval", {})
    fields(design, "design", errors, revision=str, preview=str)
    fields(approval, "approval", errors, revision=str, by=str, reference=str, approved=bool)
    if approval.get("approved") is not True or approval.get("revision") != design.get("revision"):
        errors.append("design approval missing or stale")
    tasks = check_assignments(data.get("assignments", []), errors)
    seen = set()
    passed_criteria = set()
    for i, row in enumerate(data.get("criteria", [])):
        tag = f"criteria[{i}]"
        fields(row, tag, errors, id=str, task=str, result=str, head=str, evidence=str)
        cid = row.get("id")
        if cid in seen or row.get("task") not in tasks:
            errors.append(f"{tag} duplicate ID or unknown task")
        seen.add(cid)
        if row.get("result") != "passed" or row.get("head") != data.get("head"):
            errors.append(f"{tag} ({cid}) verification failed or stale")
        else:
            passed_criteria.add(cid)
    if not seen:
        errors.append("no acceptance criteria")
    check_planned(data, tasks, passed_criteria, errors, required=strict_loop)
    check_verification(data, errors, required=strict_loop)
    check_proof(data, errors, required=strict_loop)
    known = {*tasks, *data.get("planned_tasks", [])}
    check_grill(data, errors)
    check_review(data, known, errors, required=strict_loop)
    check_blockers(data, known, errors)
    check_loop_state(data, errors, halts, required=strict_loop)
    return errors, halts


def check_run(data: dict) -> list[str]:
    errors, halts = _check_run_core(data, strict_loop=False)
    return [*halts, *errors]


def check_loop(data: dict) -> tuple[list[str], list[str]]:
    return _check_run_core(data, strict_loop=True)


def check_merge(data: dict) -> list[str]:
    errors = check_run(data)
    if data.get("scope") != "full":
        errors.append("scope stops before merge")
    pr = data.get("pr", {})
    fields(pr, "pr", errors, state=str, draft=bool, conflicts=bool, blocking_threads=int,
           head=str, base=str, checked_head=str, policy_known=bool, review_required=bool,
           review=str, evidence_shared=bool, required_checks=list, checks=dict)
    if pr.get("state") != "open" or pr.get("draft") is not False:
        errors.append("PR must be open and ready")
    if pr.get("conflicts") is not False or pr.get("blocking_threads") != 0:
        errors.append("resolve conflicts and blocking threads")
    if pr.get("policy_known") is not True or pr.get("evidence_shared") is not True:
        errors.append("confirm policy and reviewer access to proof")
    for key in ("base", "head"):
        if pr.get(key) != data.get(key):
            errors.append(f"PR {key} differs from reviewed revision")
    if pr.get("checked_head") != data.get("head"):
        errors.append("CI covers a different revision")
    if pr.get("review") != "approved" and not (
        pr.get("review_required") is False and pr.get("review") == "not_required"
    ):
        errors.append("review unresolved")
    required = pr.get("required_checks", [])
    checks = pr.get("checks", {})
    names(required, "required_checks", errors)
    names(list(checks), "checks", errors)
    if not all(type(state) is str for state in checks.values()):
        raise ValueError("check results must be strings")
    for name in required:
        if checks.get(name) != "success":
            errors.append(f"required check {name!r} missing or unsuccessful")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check-run", "check-merge", "check-loop"))
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.snapshot.read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object, parse_constant=reject_constant)
        if args.mode == "check-loop":
            reasons, halts = check_loop(data)
        else:
            halts = []
            reasons = check_run(data) if args.mode == "check-run" else check_merge(data)
    except (ValueError, OSError, RecursionError) as error:
        print(f"Invalid snapshot: {error}", file=sys.stderr)
        return 2
    if halts:
        print("Halted:", *halts, *reasons, sep="\n- ")
        return 3
    if reasons:
        label = "Continue:" if args.mode == "check-loop" else "Blocked:"
        print(label, *reasons, sep="\n- ")
        return 1
    prefix = "Loop complete and consistent." if args.mode == "check-loop" else "Snapshot consistent."
    print(f"{prefix} Recheck live facts and authority. No action taken.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
