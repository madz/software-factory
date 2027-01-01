# Handoff from Claude Code

Two fictional examples. A model can generate these when warned about a limit. A user can also say “Prepare a handoff to Codex now.” The second example deliberately omits a file to demonstrate recovery. Neither block authorizes a real write.

## Codex with the same checkout

```text
Continue INV-42 checkpoint 6 from Claude Code, 2026-12-15 04:10 UTC.
A usage warning interrupted PR preparation. A draft creation timed out.
First look up example/billing PRs with head example:undo-invoice and base main.
Do not create another PR. If access is absent, keep the write unknown.

Goal is Undo until dismissal, with Retry after a failed restore. Draft only.
Models chosen by the user are Claude Code for planning, Codex for
implementation, and Claude Code for verification and review.
Reuse https://github.com/example/billing/issues/42. Task INV-42, last
confirmed update T3-review. The T4 draft link update is pending until
the PR is verified. Read all issue comments before posting it once.
Verify current scope. No promotion or merge. See plan.md decision 3 for D2
approval and preview.html for the agreed states. The owner expects no data loss.
T1 archive and T2 undo passed unit checks on the recorded head; planned tasks T1-T2 are done, E2E verification (`factory-verify`) is pending on the new test tree, T3 review resolved a missing error message, T4 draft needs reconciliation and T5 report remains.
Loop iteration 2, consecutive stalls 0 of 3. Never drop planned items or reset attempt/stall counts.

Shared checkout example/billing, branch undo-invoice. Base main at
b36088f935963ced4309761f5fdb6484e23db4d6. Reviewed head
d24ab81dc57c4fac2a7cd1a3097feec5a88c9c8f. No staged changes.
After the timeout a verifier left tests/restore.test.ts untracked, attempt 1.
It stopped. No other writers. Preserve the user's unstaged notes.md.
Inspect src/invoices.ts and the new test. npm test passed before the new
test. The test and latest tree have not been verified. CI is unknown.
Compare the actual D2 preview and criteria with the decision. Pause if
approval is missing or behavior changed. Freeze any newly active or
unknown writer’s files until stopped. Keep attempts, maximum two.
After the read, reconcile newer edits, run the focused test and affected
suite, review the change and refresh proof before updating the one draft.
Report actual draft state, evidence and any missing access.
```

Attachment list for a shared checkout — no uploads. Confirm the plan, preview, implementation and new test exist locally. If the checkout differs, stop before writing and identify the missing files.

## ChatGPT without the checkout

```text
Continue INV-42 checkpoint 6 from Claude Code, 2026-12-15 04:10 UTC.
A usage warning interrupted draft preparation. Stay local in this chat.
First check which attachments you received. Never publish or merge.
The draft write timed out. Check live status only if authorized and available
for example/billing, head example:undo-invoice, base main. Do not retry.

Goal from #42 is Undo until dismissal, with Retry after a failed restore.
The user chose Claude Code for planning and review and Codex for implementation.
Neither runs in this chat. Ask before doing their work with another model.
Tracker https://github.com/example/billing/issues/42. Last confirmed
update T3-review, pending T4 draft link. Keep it unsent in this chat.
An authorized coordinator should check for it before posting once.
D2 approval is recorded in plan.md decision 3. Planned tasks T1-T2 passed unit checks on d24ab81dc57c4fac2a7cd1a3097feec5a88c9c8f before a new test; E2E verification (`factory-verify`) is pending on the updated tree. Loop iteration 2, consecutive stalls 0 of 3.
T3 review fixed the missing error. T4 reconcile draft, T5 report.
Expected files are plan.md, preview.html, src/invoices.ts and the untracked
tests/restore.test.ts. The verifier stopped after attempt 1. No live writers.
Compare the actual D2 preview and criteria with the decision. Pause for
missing approval or changed behavior. Freeze any active or uncertain
writer’s files until stopped. Preserve attempt counts, maximum two.
If the test is absent request that file. Review available code against D2
while waiting. Do not claim a test run without a runnable project.
The next coding session should reconcile head and draft, run the new test
and affected suite, review changes and refresh evidence. Return a draft
summary and exact remaining checks. No CI result is available.
```

For this simulated transfer the intended attachments are plan.md (decisions), preview.html (approved states) and src/invoices.ts (change). The missing local test is still needed. No real customer project is distributed.
