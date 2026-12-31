# Optional offline checks

Use Python 3.10 or newer from a checkout (CI tests Python 3.11 and 3.14). No third-party packages. Try the **fictional, passing** [snapshot](../examples/snapshot.json).

```sh
python3 tools/check.py check-run examples/snapshot.json
python3 tools/check.py check-merge examples/snapshot.json
python3 tools/check.py check-loop examples/snapshot.json
```

For real work, create a separate private JSON file with **actual** values. Never publish it. The commands read one file. They do not inspect Git, contact GitHub, start agents or grant permission. A consistent snapshot only says the supplied fields agree. Evidence content, source authenticity, completeness, authority, branch rules, pending deployments and current state need a live review.

## Record format

Use UTF-8 JSON. Name every required field as in the example. Do not supply guessed values. Missing data must stop the decision. Extra fields are ignored.

| Fields | Meaning and manual equivalent |
| --- | --- |
| `scope`, `base`, `head` | Use local, draft, ready or full. Record the reviewed base and head as full lowercase 40-character commit IDs. Recheck local diffs separately. |
| `design`, `approval` | Design revision and preview location, matching revision, a named approver, decision reference and boolean approved. Verify the underlying decision. |
| `assignments` | Nonempty list of write tasks with unique IDs, owner, literal relative paths using forward slashes, positive integer wave, optional `depends_on` list (acyclic and referencing earlier waves), attempt 1 or 2 and state done. Only simultaneous tasks share a wave. Paths are compared case-insensitively and include descendants. Check aliases and shared resources manually. |
| `criteria` | Nonempty list with unique IDs, associated task ID, result passed, tested head and nonempty evidence reference. Compare against all approved criteria, not just those entered. |
| `planned_tasks`, `planned_criteria` | Required in `check-loop` (validated when present in `check-run` and `check-merge`). Immutable lists of every planned task and criterion ID; every ID must appear as `done` / `passed` on `head`. |
| `verification` | Required in `check-loop` (validated when present in `check-run` and `check-merge`). Object with `stack`, `head` (matching `run.head`), `backend_isolated` (`true`), `seeded` (`true`), `e2e_status` (`passed`), `teardown_confirmed` (`true`), `evidence`, optional `execution_surface` (`localhost_browser`, `phone_emulator`, `phone_simulator`, `desktop_app` or `cli_runtime`; rejects `headless_only` / `script_only`) and optional `backend_target` (`local_emulator`, `local_server` or `authorized_staging`; rejects `production`). |
| `proof` | Required in `check-loop` (validated when present in `check-run` and `check-merge`). Object with `report` (non-empty path/label), `head` (matching `run.head`), `self_contained` (`true`), `redacted` (`true`), `shared_chat` (`true`) and `issue_status` (`posted`, `local_only`, `pending_draft` or `opted_out`; `posted` is rejected under `scope: "local"` and `local_only` is rejected under non-local scopes). When `run.diff_fingerprint` is present, `proof.diff_fingerprint` must match it. |
| `loop` | Required in `check-loop` (validated when present in `check-run` and `check-merge`). Object with `iteration`, `max_iterations`, `consecutive_stalls`, `max_stalls` and `status` (`in_progress`, `complete`, `blocked`, `handoff_emitted` or `authorized_stop`). Trips exit code `3` on `blocked`, `handoff_emitted`, `authorized_stop`, `consecutive_stalls >= max_stalls`, or an incomplete run reaching `max_iterations`. |
| `review` | Required in `check-loop` (validated when present in `check-run` and `check-merge`). Object with `head` (matching `run.head`), `reviewer`, `independent` (boolean, false for a self-review), `verdict` (`in_progress`, `changes_requested` or `passed`) and `findings`. Each finding has a unique `id`, `severity` (`blocking` or `minor`), `status` (`open`, `resolved` or `accepted`), `summary` and an optional `task`. A blocking finding must be resolved. When `run.diff_fingerprint` is present, `review.diff_fingerprint` must match it. |
| `grill` | Optional. Object with `status` (`in_progress`, `agreed` or `skipped`) and `reference`. An open grill round blocks. |
| `blockers` | Optional list. Each entry has a unique `id`, `reason`, `owner`, `status` (`open` or `resolved`) and an optional `task`. An open blocker blocks, but does not halt independent work. |
| `diff_fingerprint` | Optional non-empty string for uncommitted local trees. When present on `run`, `verification.diff_fingerprint` must match it so post-verification local edits invalidate stale E2E proof. |
| `pr` | Required only for check-merge. Use full scope, open state, draft false, conflicts false, blocking_threads zero, evidence_shared true. Confirm live identity, target and approval independently. |
| `pr.head`, `pr.base`, `pr.checked_head` | Current source and target must match the reviewed pair. Only record the source revision covered by CI after confirming the relationship to any merge group or test commit. |
| `pr.review_required`, `pr.review` | Boolean and approved, or false and not_required if policy permits. Never use not_required for a pending or negative review. |
| `pr.policy_known`, `pr.required_checks`, `pr.checks` | Set true only after inspecting effective policy. List distinct expected identities and map each to its actual result. Include the provider in names where necessary. Only success satisfies a required check. An empty list requires explicit confirmation from live rules. Extra nonrequired results still need human or assistant review. |

**Exit codes.** `0` means internally consistent (and loop complete for `check-loop`), `1` means incomplete or blocked (for `check-loop`, prints `Continue:` with exact remaining items), `2` means invalid invocation, file, JSON or field type, and `3` (`check-loop` only) means halted by the stall circuit breaker, iteration cap or explicit external blocker (`Halted:`). Change the example's PR head in a private copy and the merge check should exit `1`. Never edit a snapshot just to make it pass. Fix the underlying issue and refresh it.

## See the run as a progress board

```sh
python3 tools/board.py .factory/run.json --live       # new runs, watch with history and open once
python3 tools/board.py .factory/run.json              # writes .factory/run.board.html
python3 tools/board.py .factory/run.json --watch      # rebuilds it on each change until Ctrl-C
python3 tools/board.py .factory/run.json --history    # also records changes for the timeline
```

An installed pack contains the same tools in the `software-factory` skill folder. For example, use `python3 .claude/skills/software-factory/scripts/board.py` or `python3 .agents/skills/software-factory/scripts/board.py` from the project root. The Markdown edition has no scripts.

For a resume, the assistant compares the exact `--board-url` with available browser tabs and supplies the result to the CLI. Use `--resume open` for an existing tab, `--resume closed` only after confirming absence, or `--resume unknown` when tab access is limited. Each records history. Only `closed` launches a browser. The CLI does not inspect browser data. Keep the same ledger and output path. A private, empty `.watch.lock` file beside the ledger prevents competing watchers and can remain after exit.

A visible board reloads every 5 seconds while live and every 10 seconds after its watcher stops, even if the run has finished. This lets an open local file detect a restart without a server. Pause refresh or close the tab to stop these checks. Hidden tabs, active edits, selected text, open dialogs and unsaved review notes prevent automatic reloads. Keep a stable run ID to preserve the selected view and saved notes across title changes. A tab loaded before this update may need one refresh to load the new code. To avoid duplicates, do not repeat `--live` on resume.

The assistant starts the board when a run starts or resumes. Installation alone opens nothing. Say “no board” to opt out. Manual commands without flags still write a single snapshot. Use `--history --watch` for live updates without opening a browser. If opening fails, the watcher continues. Open the printed HTML path in a browser. It works offline and shows the stages, a task dependency graph, a task list, the criteria and the same open items as `check-loop`. Try the fictional [example board](../examples/board.html), built from [run-in-progress.json](../examples/run-in-progress.json). Use `-o` to choose another output file.

Select a task to see its owner, files, blockers and evidence. Mark it **Looks good**, **Question** or **Change request**, add a note, then choose **Copy review** and paste the message to your assistant. Notes stay in that browser. They never change the run record and are not an approval.

Choose **Mark as reviewed** when you finish. The browser saves the status of every task and criterion. On later builds the board marks what changed, shows the old and new status and offers a **Changed since review** filter. This is a personal bookmark, not an approval.

The board uses the record format above and accepts an incomplete run. Missing data shows as “Not recorded”. A pass from another revision shows as “Out of date”. These optional fields only affect the display.

| Field | Use |
| --- | --- |
| `title`, `run_id`, `updated_at` | Name of the run, a stable ID and an ISO 8601 time. History is kept per `run_id`, or per title without one. Without a time, the board uses the time the file changed. |
| `assignments[].title`, `assignments[].note`, `criteria[].title` | Short plain descriptions, and the reason a task is blocked or reopened |
| `assignments[].state` | `waiting`, `ready`, `in_progress`, `needs_correction`, `blocked` or `done`. For a task that has not started, the board works out ready or waiting from its dependencies. |

### Keep a history

With `--history`, each build compares the run with `run.events.jsonl` beside it and appends what changed: tasks, attempts, criteria, stages and the loop. Existing lines are never rewritten. The **Timeline** view then shows how long each task and stage spent in each state, with marks for retries, new iterations and stalls. Times show when the tool saw a change, so refresh after each ledger update or combine it with `--watch`. Damaged lines are skipped and counted on the page. The log is private, like the run record.

### Share a public summary

```sh
python3 tools/board.py .factory/run.json --public
```

This prints Markdown with a stage table and a Mermaid task diagram for a GitHub issue. It contains only stage names, statuses, counts and task IDs such as `T1`. Other IDs become “Task 1”. Titles, owners, paths, notes, evidence and revisions are left out. The tool never posts. Read the text, then follow the [issue tracking procedure](../skills/software-factory/references/issue-tracking.md).

### List several runs

```sh
python3 tools/board.py run-a.json run-b.json --index runs.html
```

This builds each board and one index page with status, current stage, progress and links. Runs that need attention come first. A file that cannot be read appears as an error row and does not stop the others.

**Exit codes.** `0` means the board was written and `2` means it was not. The result says nothing about whether the run is complete. Use `check-loop` for that. The board contains owners, paths and evidence from your private record. Keep it private, or redact it before sharing.

## Wiring `check-loop` as a deterministic stop hook

Store the live run ledger privately (for example `.factory/run.json`, excluded via `.git/info/exclude`). Harnesses that support stop hooks or shell wrappers can invoke `check-loop` before accepting turn completion:

```sh
python3 tools/check.py check-loop .factory/run.json
# exit 0 -> all planned tasks & E2E criteria verified; safe to finish
# exit 1 -> remaining items printed; feed stdout back into the agent to keep iterating
# exit 3 -> stall circuit breaker or external blocker; stop and escalate / emit CONTINUE.md
```

A host without Python can perform the same comparisons from the table and skill text. A host without a way to check live rules must stop before merging either way.
