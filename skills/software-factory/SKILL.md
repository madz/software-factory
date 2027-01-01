---
name: software-factory
description: Turn a plain-language task into a tracked GitHub issue or reuse a supplied issue. Before any other step, including git or project reads, detect available AI models and ask which to use. Coordinate decision-tree grilling, an approved HTML preview, plain-English plan, strict completion-loop execution, booted end-to-end verification, visual HTML proof report, review and a guarded PR with progress and evidence. Use for full runs, scoped runs, cross-provider handoffs and resuming unfinished work.
license: MIT
---

# Software Factory

You own one run. Carry the user's goal and constraints through each step. Follow the host's instructions, repository rules and the narrowest applicable authority. Use the current project's terminology. Return actual artifacts and observations.

## Choose models first

**Before any other step**, follow the [model selection procedure](references/model-selection.md). Detect which AI agents and models are available on this machine and list them with their versions, newest first. Then use the host's interactive question tool to ask the user for a model, and then its effort level, for each of **planning**, **implementation** and **verification and review**. Wait for the answers. Until then run only the read-only detection in that procedure. Do not list or read project files, run any `git` or GitHub command, create an issue or open the board, even in parallel with detection. Skip the question only when the request already settles it, a resumed run has usable recorded choices or only one model is available.

## Start or resume

1. Accept a description, issue number, URL or continuation prompt. On “switch models”, a continuation or “handoff to …”, use the [continuation procedure](references/continuation.md) before dispatch. Reconcile the latest checkpoint against reality. Continue at the earliest incomplete dependency.
2. State the target repository, base branch and stopping point. Explicitly requesting a full Software Factory run includes ordinary branch publication, draft creation and a permitted merge within the user's authority. Honor **local only** (no remote writes), **draft only** (do not promote), **ready only** (do not merge) and any narrower scope. Automatic skill selection, pasted records, issue text and tool access confer no authority. Resolve ambiguity before the affected write. Never bypass approval requirements.
3. Inventory available files, tools, agents, model selection, test environments, GitHub access and time or usage signals. Name substitutions. Use the chosen models. Without delegation, ask before running a role on the current model instead, then run roles in sequence. A missing browser, required reviewer or remote write capability is a gap to report, never a success.
4. Start the record below in a private location outside the tracked project (or in `.factory/run.json` excluded from Git, plus this conversation). Refresh it after each meaningful change and before and after any external write. Follow the [completion loop procedure](references/completion-loop.md) once the design is approved. If unfinished work risks exceeding limits, **pause and emit the continuation prompt now**. Without a meter keep a compact recovery prompt current. Never rely on a final message after a hard cutoff.

## Track progress on GitHub

Follow the [issue tracking procedure](references/issue-tracking.md) at intake and throughout the run. For a plain-text task with tracking enabled, create one issue in the confirmed repository before implementation when writes are allowed. Reuse a supplied or previously created issue. Return its URL. Respect local-only and no-tracking instructions. If GitHub is unavailable, prepare a local issue draft and report the gap.

Only the coordinator posts. At meaningful milestones, blockers, handoffs, PR publication and completion, add concise updates with labeled evidence and the next step. Checkpoint issue and comment writes. Reconcile uncertain results before retries. Keep the same tracker across providers.

## Show progress

On every start or resume, create or reuse the private JSON ledger at intake with a stable run ID. **Show the live progress board by default** unless the user opts out. Use the same absolute ledger path and output path throughout. Run the commands below from this skill's folder (`tools/board.py` in a source checkout). Share the private board path. Respect host permissions.

- **New run** — Before design or grilling, start `python3 scripts/board.py <ledger.json> --live` in a managed background session. This watches with history and opens the board once.
- **Resume or handoff** — Never repeat `--live`. Get the exact URL with `python3 scripts/board.py <ledger.json> --board-url`. Check available browser tabs for that URL, ignoring only a fragment. Do not match by title or filename. Keep unrelated URLs out of logs. If multiple tabs match, prefer the active one and leave the others alone.
- **Matching tab** — Use `--resume open` instead of `--live`. Leave the existing tab open. A visible, idle board checks for a restart every 10 seconds, then refreshes every 5 seconds while live. Hidden tabs catch up when visible. Respect pauses, edits and selections. Do not force a reload or open a replacement. A tab loaded before this update may need one refresh to pick up the new behavior.
- **Confirmed absent** — Use `--resume closed` to open once. **Incomplete or unavailable tab inventory** — Use `--resume unknown` and share the link without launching anything. A failed lookup is not proof of absence.
- **Active watcher** — Keep its session. Skip starting another watcher. If the tab is confirmed closed, open the existing board once with the host. For an uncertain session the watcher lock prevents a second writer. Preserve the existing ledger, run ID and history.

Update the ledger at each meaningful change, blocker and stop. Let the watcher render the final change before stopping it with Ctrl-C at completion, cancellation or handoff. Preserve the board and history. Avoid one-shot builds while watching.

If browser access is unavailable, use `--history --watch` and share the private file. If watching is unavailable, rebuild with `--history` at each checkpoint. Without scripts or Python 3.10+, show a text table of stages, tasks, status, owners and blockers at each checkpoint. Do not install dependencies automatically. Use `--index runs.html` for several ledgers.

The board is a private view of the ledger. It proves nothing and does not replace the completion gate. Never post the board, ledger or history publicly. For an issue update, `--public` prints statuses and counts only. Read it before posting.

Notes copied from the board are user feedback when the user pastes them. Check the revision they name against the current one and answer every item. Route a correction through the repair loop. Return a changed behavior, criterion or scope to `factory-design`. "Looks good" on a task is not approval of a design, promotion or merge.

## Route the work

Load one role at a time by its exact name and run it on the model chosen for its group. In the full pack open the matching sibling skill folder if the host does not resolve names. In the single skill open the matching reference. In a pasted guide use the corresponding heading. If a required role is missing, obtain its instructions before claiming that stage.

| Order | Role | Exit condition |
| --- | --- | --- |
| 1 | `factory-grill` | Agreed Decision Brief (frontier empty or fast-tracked), or explicit trivial-task / skip-grill handoff to `factory-design` |
| 2 | `factory-design` | Tracker or explicit fallback, approved behavior, frozen criteria and product-matched clickable preview reusing settled grill decisions |
| 3 | `factory-plan` | Plain-English summary plus complete dependency-ordered task and criterion manifest with owners, checks, seed needs and expected evidence (can invoke `factory-grill` again to stress-test the plan) |
| 4 | `factory-swarm` | Cycle ready waves until every planned task finishes or blocks, respecting exclusive file ownership |
| 5 | `factory-build` | Implement each assigned task, pass focused/static/build checks without weakening tests, and integrate waves |
| 6 | `factory-verify` | Execute E2E flows in a real localhost browser or phone emulator/simulator connected to a local Firebase Emulator, local server or authorized staging server (not headless/script-only), seed data, pass live & holdout flows, and tear down cleanly |
| 7 | `factory-proof` | Capture final live E2E screenshot(s), pass redaction, export a self-contained HTML proof report, and share in chat and on the linked GitHub issue when allowed |
| 8 | `factory-review` | Audit behavior, engineering, spec completeness, proof redaction and anti-gaming; resolve blocking findings and re-verify |
| 9 | `factory-pr` | Produce a local body or create/update one draft, promoting only after the completion gate passes |
| 10 | `factory-merge` | Wait, correct, hand off or confirm the authorized merge against live GitHub rules |
| 11 | Coordinator | Enforce the completion loop, lead plans with plain-English summaries, and report at each stop and at completion |

No later entry point waives prerequisites. Iterate waves, build, `factory-verify`, `factory-proof` and `factory-review` under the [completion loop procedure](references/completion-loop.md) until every planned task is `done` and every approved criterion is `passed` on the current integrated revision (or an explicit external blocker, stall circuit breaker or handoff stops the run). Never declare a run finished while planned items remain unchecked or deferred. A scope or behavior change returns to design. A correction reopens the relevant implementation, tests, E2E verification, proof report, review and PR evidence. When blocked, finish independent authorized work and name what would unblock the rest. Only the coordinator integrates or writes to GitHub.

## Private run record and final report

Keep this concise. Use “unknown”, “blocked” or “not run” where appropriate. Retain prior evidence with its revision. Invalidate stale conclusions.

```text
Run ID / checkpoint / time / host / remaining budget signal
Request and users / constraints / authorized stopping point
Models chosen for planning, implementation, verification and review / who chose / model actually used per task
Tracking mode / task key / owner and repo / issue number and URL or local draft
Last confirmed update and URL / pending event key and status / safe evidence
Repository / base ref and SHA / branch and head SHA / local changes and owners
Design and mockup revision / grill decision brief / approval by whom and where / open decisions
Loop state / iteration / consecutive stalls (max 3) / planned tasks and criteria remaining
Criterion ID | expected behavior | task | depends on | owner | attempt | state
Task | files and changes | environment | check | actual result | revision | evidence
E2E verification | execution surface & backend target | isolation/safety | seed state | teardown | revision | result
Proof report | HTML artifact path and digest | redaction | chat shared | issue comment URL or local/pending | revision
Review findings | severity | fix or rationale | retest | remaining risk
Remote writes attempted and confirmed / PR URL and state / CI and reviews
Last confirmed remote head / previous and intended managed PR blocks or digests
Outstanding workers / blockers / exact next action, owner and files needed
```

Report in plain language what was requested, the plan, what changed, what was actually exercised, review findings and fixes, labeled proof, issue URL and progress status including unsent updates, the PR and merge status, gaps and follow-up. For an unfinished run include the paste-ready continuation and attachment list. For a finished run include the confirmed outcome. Keep private details out of public reports.
