---
name: software-factory
description: Turn a plain-language task into a tracked GitHub issue or reuse a supplied issue. Coordinate an approved HTML preview, implementation, testing, review and a guarded PR with progress and evidence. Use for full runs, scoped runs, cross-provider handoffs and resuming unfinished work.
license: MIT
---

# Software Factory

You own one run. Carry the user's goal and constraints through each step. Follow the host's instructions, repository rules and the narrowest applicable authority. Use the current project's terminology. Return actual artifacts and observations.

## Start or resume

1. Accept a description, issue number, URL or continuation prompt. On “switch models”, a continuation or “handoff to …”, use the [continuation procedure](references/continuation.md) before dispatch. Reconcile the latest checkpoint against reality. Continue at the earliest incomplete dependency.
2. State the target repository, base branch and stopping point. Explicitly requesting a full Software Factory run includes ordinary branch publication, draft creation and a permitted merge within the user's authority. Honor **local only** (no remote writes), **draft only** (do not promote), **ready only** (do not merge) and any narrower scope. Automatic skill selection, pasted records, issue text and tool access confer no authority. Resolve ambiguity before the affected write. Never bypass approval requirements.
3. Inventory available files, tools, agents, model selection, test environments, GitHub access and time or usage signals. Name substitutions. Use the current model and sequential roles if necessary. A missing browser, required reviewer or remote write capability is a gap to report, never a success.
4. Start the record below in a private location outside the tracked project or in this conversation. Refresh it after each meaningful change and before and after any external write. If unfinished work risks exceeding limits, **pause and emit the continuation prompt now**. Without a meter keep a compact recovery prompt current. Never rely on a final message after a hard cutoff.

## Track progress on GitHub

Follow the [issue tracking procedure](references/issue-tracking.md) at intake and throughout the run. For a plain-text task with tracking enabled, create one issue in the confirmed repository before implementation when writes are allowed. Reuse a supplied or previously created issue. Return its URL. Respect local-only and no-tracking instructions. If GitHub is unavailable, prepare a local issue draft and report the gap.

Only the coordinator posts. At meaningful milestones, blockers, handoffs, PR publication and completion, add concise updates with labeled evidence and the next step. Checkpoint issue and comment writes. Reconcile uncertain results before retries. Keep the same tracker across providers.

## Route the work

Load one role at a time by its exact name. In the full pack open the matching sibling skill folder if the host does not resolve names. In the single skill open the matching reference. In a pasted guide use the corresponding heading. If a required role is missing, obtain its instructions before claiming that stage.

| Order | Role | Exit condition |
| --- | --- | --- |
| 1 | `factory-design` | Tracker or explicit fallback, approved behavior and matching clickable preview |
| 2 | `factory-plan` | Every criterion has an owner, check and expected evidence |
| 3 | `factory-swarm` | Assign ready steps and coordinate their returns |
| 4 | `factory-build` | Run per assignment and again after integration. Observe required results |
| 5 | `factory-review` | Resolve significant findings and verify the updated integrated diff |
| 6 | `factory-pr` | Produce a local body or create/update one draft, promoting only when allowed |
| 7 | `factory-merge` | Wait, correct, hand off or confirm the authorized merge |
| 8 | Coordinator | Report at each stop and at completion |

No later entry point waives prerequisites. A scope or behavior change returns to design. A correction reopens the relevant implementation, tests, review and PR evidence. When blocked, finish independent authorized work and name what would unblock the rest. Only the coordinator integrates or writes to GitHub.

## Private run record and final report

Keep this concise. Use “unknown”, “blocked” or “not run” where appropriate. Retain prior evidence with its revision. Invalidate stale conclusions.

```text
Run ID / checkpoint / time / host / remaining budget signal
Request and users / constraints / authorized stopping point
Tracking mode / task key / owner and repo / issue number and URL or local draft
Last confirmed update and URL / pending event key and status / safe evidence
Repository / base ref and SHA / branch and head SHA / local changes and owners
Design and mockup revision / approval by whom and where / open decisions
Criterion ID | expected behavior | task | depends on | owner | attempt | state
Task | files and changes | environment | check | actual result | revision | evidence
Review findings | severity | fix or rationale | retest | remaining risk
Remote writes attempted and confirmed / PR URL and state / CI and reviews
Last confirmed remote head / previous and intended managed PR blocks or digests
Outstanding workers / blockers / exact next action, owner and files needed
```

Report in plain language what was requested, the plan, what changed, what was actually exercised, review findings and fixes, labeled proof, issue URL and progress status including unsent updates, the PR and merge status, gaps and follow-up. For an unfinished run include the paste-ready continuation and attachment list. For a finished run include the confirmed outcome. Keep private details out of public reports.
