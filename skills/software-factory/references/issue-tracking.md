# Track one task in one GitHub issue

The coordinator owns issue creation and updates. Start tracking at intake, before implementation. A GitHub issue is a shared progress record. Keep private working notes and the continuation file separate.

## Resolve the destination

1. Honor the user's scope first. **Local only** means no remote writes. **No issue tracking** means do not create or comment on issues, even if PR work is authorized. Do not queue opted-out messages for later. A normal request to run Software Factory on a task includes issue tracking in the intended repository when permitted. Draft-only and ready-only limit the PR stage. Issue tracking never grants permission to push, promote, merge or change repository settings.
2. Use a supplied issue link, number or recorded issue URL. Validate the repository and issue identity, read its body and all pages of comments, and check subsequent decisions. A PR is not an issue for this workflow. If the supplied issue is inaccessible, ambiguous, closed or belongs to another project, resolve the discrepancy before writing. Never create a substitute merely because lookup failed.
3. For a plain description, identify the target from the user's project and confirm the owner, repository, visibility, instructions, issue templates and availability of issue writes. Ask only for a missing decision, such as which repository to use. Never guess between forks. Do not publish private work in a public repository.
4. Before creating, inspect the run record and look for an existing issue for this task. Check open and closed issues, excluding PRs. Reuse a confirmed match. A similar title alone is insufficient. Ask about genuinely ambiguous matches. A new task with no matching tracker gets **one new issue**. Workers, subtasks, retries and new providers all use the same issue.
5. If issues are disabled, the host cannot write, or safe publication is impossible, give the user the concrete reason and keep a sanitized, ready-to-post issue and updates locally. Continue independent work. Resolve access and check for an existing issue again before publishing. A local draft has no GitHub number. Report it as pending.

## Create the issue

Use the repository's template when available. Write a short, action-oriented title. Summarize the outcome and users in your own words. Mark unconfirmed requirements as open. Keep the title, body and update text safe for that audience. Avoid verbatim chats, incidental mentions, confidential information and accidental closing instructions. Use a stable, opaque, non-sensitive task key. Replace TASK_KEY in the template with that key. Save the key, repository, intended content and pending state privately **before** the write.

```markdown
## Goal
[What should change, for whom and why.]

## Acceptance criteria
- [ ] [C1 · observable outcome]
- [ ] [C2 · failure or recovery behavior]

## Plan and current state
[Known constraints, next decision or proposed steps. State what is still provisional.]

## Verification
[How to verify the result and what evidence will be shared.]

<!-- software-factory:task:TASK_KEY -->
```

Use the host's GitHub connector or a supported CLI. For example, with a validated repository and a reviewed body in a private temporary file, use `gh issue create --repo OWNER/REPO --title "Allow undo after archiving an invoice" --body-file issue.md`. Read back the actual issue and save its **owner, repository, number and canonical URL** in the run record. Give the user the link promptly. Read new comments just as for a supplied issue. Creating a tracker never substitutes for design approval.

## Post progress with evidence

Before posting, refresh the issue and read new comments. If they change the requirements, reconcile with the user and revisit design approval. Add concise comments to the same issue at meaningful milestones. Combine adjacent events if they convey the same news. For longer work post when a testable part lands or a blocker changes. Avoid repetitive pings, per-command logs and unsupported promises of background monitoring.

| Milestone | Report and show |
| --- | --- |
| Design and plan | Approved revision, acceptance criteria, planned task count, next work and safe preview or decision summary |
| Implementation | Observable wave progress, remaining planned tasks and a relevant commit or sanitized example |
| End-to-end verification | Booted stack, isolated local backend/emulator, seeded state, real-flow and reload results, teardown status and sanitized proof |
| Visual proof report | Final E2E screenshot summary, redacted self-contained HTML proof report status, revision and reviewer-accessible link or safe excerpt (never local paths or raw private captures) |
| Review and repair | Review findings, anti-gaming check, fixes, re-verification results and loop iteration state |
| Blocker, pause or transfer | Impact, last verified result, stall or access reason, decision needed and next step. Keep the private handoff out of the issue |
| PR and conclusion | PR link, CI and review state, completion-gate status, then confirmed merge commit or actual stopping point |

```markdown
### [Milestone] · [status]
[What changed for the user or what is blocking progress.]

**Evidence**
- [Label and accessible link or redacted excerpt] — [what it demonstrates, revision and outcome]

**Next step** — [action and owner, or confirmed outcome]

<!-- software-factory:update:TASK_KEY:EVENT_KEY -->
```

For a status overview, `scripts/board.py <ledger.json> --public` prints a stage table and a Mermaid task diagram without titles, owners, paths or evidence. Read it, then include it in the milestone comment. It adds to the evidence above and does not replace it.

Use a new event key for a distinct result, including a retest. Reuse the original key on retry. Record the intended update before sending. Replace TASK_KEY and EVENT_KEY with the actual keys in the hidden markers. Skip an event already confirmed on the issue. Prefer links to the reviewed commit, PR, CI job, approved mockup, screenshots or safe logs that the issue audience can access. Verify each link. If no safe artifact exists, give a short reproducible observation or state what remains unverified. Never post local paths, sensitive captures, secrets or private transcripts. Do not make an artifact public just to link it.

With a verified issue number, an example is `gh issue comment 42 --repo OWNER/REPO --body-file update.md`. Read back the posted comment and record its URL, event key, evidence and state. Preserve human comments and edits. If posting fails, save the pending update, disclose the gap and continue safe work. A time-critical handoff takes priority over a comment.

## Resume without duplicates

On timeout or transfer, reconcile **before** retrying. Match the task marker and intended issue against the actual repository, then check all comment pages for the event marker and author. Use direct paginated reads when search may lag. Confirmed content means no repeat write. Conflicting edits, ambiguous matches or an uncertain result require reconciliation. Never overwrite human changes. Retry only after confirming the original write did not take effect and is no longer in flight. Preserve prior retry counts.

Link the issue in the PR and post the PR link back to the issue. A draft, queued merge, handoff or blocker is not completion. Do not close issues manually without authorization. Use closing keywords only for intended full resolution on the default branch. Confirm the actual issue state, final update and any unsent evidence in the user report.
