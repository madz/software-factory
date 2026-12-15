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
    tasks = set()
    writers = {}
    if not rows:
        errors.append("no assignments")
    for i, row in enumerate(rows):
        tag = f"assignments[{i}]"
        fields(row, tag, errors, id=str, owner=str, paths=list, attempt=int, wave=int, state=str)
        task = row.get("id")
        if task in tasks:
            errors.append(f"{tag} duplicate ID")
        tasks.add(task)
        if row.get("state") != "done" or row.get("attempt") not in (1, 2):
            errors.append(f"{tag} incomplete or retry limit exceeded")
        paths = row.get("paths", [])
        wave = row.get("wave", 0)
        if wave < 1 or not paths:
            errors.append(f"{tag} needs a positive wave and owned paths")
        names(paths, tag, errors)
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
    return tasks


def check_run(data: dict) -> list[str]:
    errors = []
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
    for i, row in enumerate(data.get("criteria", [])):
        tag = f"criteria[{i}]"
        fields(row, tag, errors, id=str, task=str, result=str, head=str, evidence=str)
        if row.get("id") in seen or row.get("task") not in tasks:
            errors.append(f"{tag} duplicate ID or unknown task")
        seen.add(row.get("id"))
        if row.get("result") != "passed" or row.get("head") != data.get("head"):
            errors.append(f"{tag} verification failed or stale")
    if not seen:
        errors.append("no acceptance criteria")
    return errors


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
    parser.add_argument("mode", choices=("check-run", "check-merge"))
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.snapshot.read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object, parse_constant=reject_constant)
        reasons = check_run(data) if args.mode == "check-run" else check_merge(data)
    except (ValueError, OSError, RecursionError) as error:
        print(f"Invalid snapshot: {error}", file=sys.stderr)
        return 2
    if reasons:
        print("Blocked:", *reasons, sep="\n- ")
        return 1
    print("Snapshot consistent. Recheck live facts and authority. No action taken.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
