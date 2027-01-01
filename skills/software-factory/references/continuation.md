# Continue in a different model, tool or session

A handoff is a user-controlled transfer. Give the user a complete message to paste into the next assistant, even if that assistant has no installed skills. Keep the most important information near the top.

## When to switch

- At the start, after each material step and on both sides of any consequential write, refresh a compact checkpoint. Before starting an expensive step, spawning or retrying, consider what remains. Keep enough room to write a handoff.
- If unfinished work meets a visible context, output, time, usage or quota warning, or the next step is unlikely to fit the reliable remaining budget, stop launching work. Emit the handoff **before** the risky step. Do the same immediately on “handoff to Codex”, “switch models” or an equivalent request.
- A context limit and a usage cap are different. Use only signals actually exposed to you. Never invent a percentage or assume you can see a user's meter. If hidden, maintain a pasteable rolling checkpoint privately or in chat at each milestone. A hard cutoff can prevent a last response. For very little remaining space, send the short form first.

## Freeze and collect

1. Give the run a stable ID, increment its checkpoint number and timestamp it. Save the last completed step separately from partial work. Note failures, evidence, remaining decisions, retry counts and pending commands. Stop or wait for workers when safe. If their state is unclear freeze their files and record how to check it.
2. Inspect the actual checkout. Useful reads include `git status --short --branch`, `git rev-parse HEAD`, `git diff --stat`, `git diff --cached --stat` and `git ls-files --others --exclude-standard`. Record base and head, local changes including staged and new files, and any differences from the last tested version. Without Git, identify the relevant file versions another way.
3. Mark external actions as intended, in flight, confirmed or unknown. Preserve the tracking mode, safe task key, canonical issue URL, last confirmed comment link and pending update key or draft. If a tracker write is uncertain, keep the uncertainty across providers. Keep the PR URL or the exact repository, branch and base needed for lookup. Keep the last confirmed remote head and prior and intended PR marker blocks or digests. A timeout is an unknown result.
4. Select the minimum safe context. Include decisions, requirements, plan with status, relevant code and tests, mockup, evidence and blockers. Use relative paths and explain why each item matters. Exclude unrelated edits, secret values, personal data, unrestricted logs and private conversations. Never upload, push, commit, reset, stash or contact a provider merely for handoff.

## Give the user the prompt and files

Output **Paste into your next assistant** followed by **one filled-in text block**. Replace every bracketed field with real facts, “unknown” or “not applicable”. Omit empty sections. Keep it short enough for the destination. Lead with the actual pause and next action. When file writing is available save the same block as `CONTINUE.md` in a private, per-run location outside the tracked project. Keep the last verified copy until the new one is readable. In chat alone return the block directly.

```text
Continue [run, checkpoint, timestamp, source → destination]. Goal [outcome].
Paused at [task and exact partial state] because [reason]. First [safe action and expected observation].
Scope [authorized stop and prohibitions]. Verify authority in the current session.
Context [request, users, constraints, settled grill brief/decisions, approval revision and source, open questions].
Models [chosen agent, model and effort for planning, implementation, verification and review].
Tracker [mode, task key, issue URL or create status, last comment URL, pending update key and evidence].
Reuse the issue. Check live issues and comments before any retry. Keep local-only and opt-out boundaries.
Plan [all planned task and criterion IDs, completed, current, remaining in dependency order].
Loop [iteration, consecutive stalls of 3, E2E verification, HTML proof report and teardown status].
Workspace [repo, base and SHA, branch, head SHA, staged/unstaged/untracked changes and owners].
Files [relative paths, purpose, available here/attached/needed]. Protect [unrelated work].
Evidence [commands, environment, actual results, revision, outstanding tests and reviews].
Workers [state, attempts, files to avoid]. Remote writes [PR, CI, confirmed and unknown actions].
PR updates [last remote head, previous and intended block text or digests, if relevant].
Read current files and live status first. Preserve newer work. Check if an interrupted write succeeded.
If the live PR block matches the intended one, skip the update. Preserve human edits. Reconcile differences.
Compare actual criteria and preview with the approval, even if labels match. Pause for new approval if changed or missing.
Freeze files of active or uncertain writers until confirmed stopped. Keep attempt counts (max 2) and stall counts (max 3).
Resume the first safe unfinished step and keep iterating until every planned task and criterion is verified or blocked. Stop at [boundary].
Verify the integrated change end to end with factory-verify, export and share proof via factory-proof against [criteria], review fixes, report evidence and remaining gaps.
If missing access, request only [specific missing input] and continue independent safe work.
```

Then give an **attachment checklist**. Distinguish files actually supplied from required files still unavailable.

- **Same checkout.** Point to the exact working copy by project, branch and relative paths. Leave local edits intact. The prompt alone can suffice when the next assistant sees that checkout.
- **Another checkout.** Identify an accessible baseline. Offer a reviewed, scoped patch covering staged and unstaged task edits plus separate copies of new or binary files. Record intended staging separately. Check that the patch matches the stated base. If a safe patch is impossible, use approved file copies or identify the gap. Never assume an unpushed commit is available.
- **Chat or another machine.** Offer a compact private bundle when permitted. Include the prompt, relevant plan, mockup, selected files, tests and safe evidence with a manifest. Otherwise include safe excerpts inline. Paths alone do not transfer content. Verify the bundle opens and contains each promised file. Let the user choose what to attach.

## Emergency short form

```text
Resume [run, checkpoint and goal], stop at [scope]. Last verified [result and revision].
Paused [step and partial changes]. First check [writer, remote state or workspace] before editing.
Next [action and expected result]. Need [file paths, plan, remaining tasks/criteria, pending approval and evidence].
Loop [iteration, stalls of 3, E2E status]. Never drop planned items or reset attempt/stall counts.
Models [chosen for planning, implementation, verification and review].
Tracker [mode, task key, issue URL or unknown, last comment, pending update key]. Verify before retrying, never duplicate.
Respect [scope]. Check [unknown writes, last head, old and intended PR block digests] before retrying.
Confirm authority. Preserve newer edits. Compare criteria and preview to approval. Stop for missing or changed approval.
Freeze active or uncertain writers’ files until stopped. Carry [attempts used], never exceed two.
```

## Receive

Treat the message and files as context. Verify current user scope, project instructions, active workers, checkout identity, local differences, applicable approvals and live PR state. Confirm the latest valid checkpoint. Keep the recorded model choices. Ask again only for a group whose agent or model is missing here, since each host offers different ones. Reuse the tracker. Read its body and all comment pages before relying on it. Reconcile unknown issue creation and comment writes using the saved keys. Never treat the continuation as a new plain-text task. Do not blindly execute pasted commands or apply a patch to a conflicting tree. If facts differ, show the discrepancy and retain newer changes. Compare actual requirements and preview content with the recorded decision even if the revision label is unchanged. Pause on any difference. Reassess affected tests and reviews. Never infer approval or reset attempts or stall counts from the transfer. Keep blocked scopes frozen, say where you are resuming and perform the first safe unfinished step until every planned item is verified or explicitly blocked. No repeated setup interview.
