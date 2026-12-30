# Enforce the completion loop

A run is not complete until every planned task is done and every approved criterion is verified on the current integrated revision. Never stop early with unfinished tasks summarized as follow-up.

## Lock the planned ledger

1. Once `factory-design` is approved and `factory-plan` produces the dependency graph, record the complete sets of **planned tasks** (`T1..Tm`) and **approved criteria** (`C1..Cn`) in the private run record. When file writing is available, maintain a machine-checkable JSON ledger (for example `.factory/run.json` outside tracked project files or excluded via `.git/info/exclude`) matching `tools/check.py` alongside an append-only progress log.
2. Treat the planned task and criterion lists as **immutable** for the run. No worker or coordinator may silently drop, defer, merge away, or weaken a planned task or acceptance criterion to reach a green state.
3. Splitting a task into finer subtasks is allowed only when all original criteria remain mapped and accounted for. Removing or relaxing any criterion requires returning to `factory-design` for explicit user re-approval.

4. Keep each task `state` current: `waiting`, `ready`, `in_progress`, `needs_correction`, `blocked` or `done`. Only `done` satisfies the gate. Record real results only. For the progress board, optionally add `title` and `updated_at` to the run, `title` to tasks and criteria, a short `note` to a task (such as its blocker) and a stable `run_id`. The gate ignores these display fields. After each ledger update, refresh the board if one is in use.

5. Record `grill` (status and reference), `review` (reviewed `head`, reviewer, whether independent, verdict and each finding with severity and status) and `blockers` (reason, owner and status) as they happen. `check-loop` requires a passed review on the current revision, no open blocking finding and no open blocker. Never mark a blocking finding `accepted` to pass.

## Iterate until the ledger is zero

Run this outer loop until the mandatory exit gate passes:

1. **Reconcile from disk first.** At the start of every wave or repair iteration, inspect real workspace state (`git status --short --branch`, `git rev-parse HEAD`, current diff, ledger) instead of relying on conversational memory.
2. **Execute all ready waves.** Use `factory-swarm` and `factory-build` to implement ready tasks in dependency order. Integrate completed wave changes, verify ownership and diff seals, and continue to the next ready wave until zero planned tasks remain incomplete.
3. **Run live end-to-end verification and export visual proof.** After integration, run `factory-verify` on the combined revision in a **real localhost browser or phone emulator/simulator** connected to the local Firebase Emulator, local server or explicitly authorized staging server—never settling for headless or script-only checks alone. Every criterion must pass on the current `HEAD` (plus uncommitted diff fingerprint when local). Then run `factory-proof` to capture final live screenshot(s) from that real surface, enforce redaction, export a self-contained HTML proof report, and share it in chat and (when authorized) on the linked GitHub issue.
4. **Run independent review.** Run `factory-review` on the integrated diff, verification evidence and exported proof report, including spec-completeness, redaction and anti-gaming checks.
5. **Feed failures back into the loop.** Any failed unit check, failed E2E criterion, holdout failure, redaction failure or blocking review/CI finding reopens only the affected task and dependent criteria. Diagnose root cause, apply a targeted fix, re-run `factory-build`, re-run `factory-verify` and `factory-proof` on the updated integrated revision, and re-run `factory-review`.
6. **Check the completion gate.** Before promoting a PR to ready, merging, or reporting completion on a local-only run, confirm:
   - Every planned task is `done` with no orphan or skipped tasks.
   - Every approved criterion is `passed` on the current integrated revision (matching both `HEAD` and any uncommitted `diff_fingerprint`).
   - `factory-verify` passed interactively on a real localhost browser or phone emulator/simulator connected to a local emulator/server or authorized staging server (never production, never headless/script-only substituted for UI flows) with seeded data and confirmed teardown, and `factory-proof` exported a redacted self-contained HTML report shared in chat (and on the linked issue when enabled). If a required real browser, emulator or backend runtime is unavailable, dependent criteria stay `unverified`: finish independent unblocked work, record `blocked-external`, and (only if draft PRs are authorized) optionally open an honest draft PR disclosing the gap—never promote to ready or merge.
   - Zero unresolved blocking findings exist in `factory-review`.
   - Zero existing tests were deleted, skipped, or weakened to pass.

When Python is available, run `scripts/check.py check-loop <ledger.json>` from the `software-factory` skill folder (`tools/check.py` in a source checkout) as a deterministic gate (and wire it into host stop hooks when supported): exit `0` permits advancing or finishing; exit `1` prints the exact remaining tasks or criteria to continue working on; exit `3` halts cleanly on a circuit breaker, `blocked` state, `handoff_emitted` or `authorized_stop`.

## Bound retries and prevent infinite loops

Keep two separate counters and carry both across handoffs:

- **Transient worker retry limit (max 2 per task).** Applies only to crashed, timed-out, or incomplete worker returns. Never reset on transfer.
- **Repair-loop stall circuit breaker (max 3 consecutive stalled iterations).** Increment the stall counter only when an iteration makes no measurable progress (same failing criterion and root cause, or zero effective diff progress). Reset the stall counter to `0` whenever a previously failing criterion turns `passed` or a distinct root cause is resolved. When consecutive stalls reach `3` (or an incomplete iteration reaches `max_iterations`), stop looping immediately (`loop.status: "blocked"`, exit `3`) to avoid burning tokens on an unresolvable defect.

## Permitted non-complete exits

Leave the completion loop before 100% verified completion **only** for one of these three explicit states (finishing any independent unblocked tasks in the DAG first when blocked):

| Exit state | `loop.status` | Condition | Required output |
| --- | --- | --- | --- |
| `authorized-stop-reached` | `authorized_stop` | User explicitly requested an earlier boundary (for example stop after preview or plan) | Record completed boundary, remaining planned items and next step |
| `handoff-emitted` | `handoff_emitted` | Context, output, time or quota limit approaches before safe completion | Save and emit `CONTINUE.md` preserving exact loop iteration, stall count and remaining items |
| `blocked-external` | `blocked` | Missing credentials, missing emulator/runtime, human policy decision, or 3-strike stall circuit breaker | Report exact failing criterion or missing capability, last verified revision, and concrete unblock action; never promote or merge |

Never report a run as finished, ready for review, or complete while any planned task is unfinished or any approved criterion is unverified.
