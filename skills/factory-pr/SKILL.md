---
name: factory-pr
description: Prepare or update one reviewed pull request draft with user impact, evidence and the tracking issue when available. Use after internal code review and again when proof changes.
license: MIT
---

# Prepare one useful draft

Require design approval, a known base and head, completed completion-loop ledger (every planned task done and every criterion verified on `head`), `factory-verify` record, redacted `factory-proof` HTML report, completed internal review and no unresolved significant finding. Return unresolved defects or unfinished planned items to the coordinator's completion loop. Missing external verification can be explained in a draft, but blocks promotion to ready. A local-only run or missing write access returns a complete local title and body. Only the authorized coordinator publishes.

## Write the body

Use the project's template and preserve required sections. Open with the outcome people can observe. Use this outline for the factory-owned portion. Remove inapplicable lines.

```markdown
<!-- software-factory:start -->
## What changes for people
[Who was affected, why it mattered and what they can do now.]

## How it works
[Technical changes, key decision and compatible behavior.]

## Evidence
| Label and link or safe excerpt | What it demonstrates | Revision and result |
| --- | --- | --- |
| [Action or check] | [Expected versus observed] | [Environment, SHA and status] |

## Review notes
[How to reproduce, remaining risks, limitations, rollback and open decisions.]
[Related issue or closing keyword when applicable.]
<!-- software-factory:end -->
```

Include real commands or steps, test counts, booted E2E verification details from `factory-verify` (app target, isolated local backend/emulator, seeded state and teardown confirmation), the redacted `factory-proof` HTML proof summary or reviewer-accessible link, the approved preview and labeled screenshots, logs or traces where useful. Distinguish unit/static tests, booted E2E verification, final visual proof reports and design preview demonstrations clearly. Use links reviewers can access at the tested revision. Check each link. Exclude local paths, restricted materials, credentials and personal data. A redacted excerpt plus steps can replace a file only if it proves the same thing. Keep the draft local if publication itself is unsafe. A missing mandatory artifact or unfinished planned item blocks promotion.

Link the canonical tracking issue, whether supplied or created from text. Use its URL for a reference. Only use `Closes OWNER/REPO#42` if the change fully resolves the issue, closure is intended and the base is the repository default. For local-only, opted-out or pending tracking, omit unavailable links. Never invent a number.

## Publish and reconcile

1. Confirm target, remote, base, authorized scope and current branch. Review exactly what will be pushed. Never include unrelated edits or push to the protected base. Checkpoint before and after writes.
2. Find a matching PR by destination repository and base, source repository and head branch. If already merged, report it. For closed, ambiguous or unexpected matches, stop and reconcile. If no PR exists after a reliable query, publish the authorized branch and create one draft. Confirm its identity before continuing.
3. For an existing PR, compare its live head with the last confirmed remote head and the reviewed local commit. If already at the reviewed commit, skip the push. For a known advance from A to B, require the remote still at recorded A, B a reviewed descendant of A and the complete A-to-B change within scope. Publish exactly B using a normal fast-forward when authorized. Never force. Stop for divergence, unknown history or another writer. Read the actual PR head back and require B. Refresh CI, reviews and evidence for B before promoting.
4. Preserve the existing PR state and all human text. Before a body write, privately save the PR identity, expected head, prior marker block (or confirmed absence) and intended block as exact safe text or SHA-256 digests. Include these in any handoff. Compare only your unique marked block in the latest body. If it matches the intended version, do nothing. If it matches the prior version, replace just that block or append once for confirmed absence. Preserve all surrounding edits. If history is unavailable, markers are malformed, the block differs from both, or a concurrent edit cannot be ruled out, stop and reconcile.
5. After a timeout read the branch, PR and latest body before any retry. A confirmed new head or intended block means that operation succeeded. Never resend the cached whole body. If a human added text after a successful update, retain it. Confirm the URL, state, body and head after each write. Respect draft-only instructions. Never demote an existing ready PR silently or claim it is a draft.
6. With authorization, complete local proof and review, mark ready and request the required reviews so ready-only checks can run. If blocked, state who must act. Record the URL, actual state, review requests and next action. Have the coordinator post the PR link and labeled proof to the same tracking issue when authorized. Do not repost an unchanged update. Return to review after new commits.
