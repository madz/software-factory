---
name: factory-merge
description: Decide whether to wait, correct, queue or merge a reviewed PR against live GitHub rules. Use after publishing or resuming. Never override branch protections.
license: MIT
---

# Protect the reviewed revision

This role never grants authority. Only the coordinator may act. Require an authorized full run, matching approved design, 100% completion-loop pass (no remaining planned tasks or criteria), fresh `factory-verify` E2E proof at the reviewed head, completed internal review with zero unresolved blocking findings, complete evidence, PR identity and intended destination. Preserve narrower scope. A local draft, draft-only or ready-only run ends at its boundary.

## Read live state

Verify repository, source, base branch, base SHA and head SHA against the record. Read current PR state, effective branch protections and rulesets, queue policy, reviews including code owners, threads, required deployments, status contexts and check runs for the revision GitHub evaluates. Paginate. Match the expected check identity and provider, including the current test merge commit or queue group where applicable. Use an authenticated connector or supported CLI. These read examples alone cannot prove policy coverage.

```sh
gh pr view 77 -R OWNER/REPO --json state,isDraft,baseRefName,baseRefOid,headRefName,headRefOid,reviewDecision,mergeable,mergeStateStatus,statusCheckRollup
gh pr checks 77 -R OWNER/REPO --required
```

## Decide in order

| Observation | Action |
| --- | --- |
| Already merged or closed | Report the real outcome. Confirm resulting commit if merged. No repeated write. |
| Draft, conflicting edits, incorrect destination or unclear policy | Hold. Resolve or hand off. Never infer permission from a green button. |
| Changed head, base or working copy | Compare changes, re-integrate as needed, refresh affected checks and evidence, re-review and verify current approvals. |
| Significant finding, unresolved blocking thread, requested change or failed check | Diagnose and fix under the existing scope. Repeat build, `factory-verify`, `factory-proof`, review, PR update and live evaluation. |
| Missing authorization, required person, unknown result or pending check | Request the specific decision if allowed. Wait for pending work. If unable to monitor, save a continuation with PR, revision and next query. |
| Required result skipped, neutral, cancelled, missing or stale | Block. Require success or documented proof the requirement does not apply. An empty list alone proves nothing. |
| No required checks or reviews | Confirm explicitly against live policy. Still require planned verification and internal review. |
| All conditions satisfied | Refresh again immediately before writing, guard the head and use the normal allowed method. |

For a required queue use its guarded enqueue operation. Never force a merge, enable an admin override, weaken a rule or approve on someone's behalf. A queue may run additional checks. Wait for its result. For direct merges use an operation conditioned on the reviewed head, such as `gh pr merge 77 -R OWNER/REPO --match-head-commit "$REVIEWED_SHA" --squash` **only** when squash is the selected permitted method. If the host cannot guard the revision, stop and hand it off.

While able to monitor, wait with bounded, spaced queries. On a timeout or interruption read the PR again before any retry. Never claim background monitoring without a running monitor. Report ready, queued, blocked or confirmed merged with URL, final commit, evidence and unresolved follow-up. A queue entry is not confirmation. The coordinator reports material blockers and the actual stopping point on the tracking issue when authorized. After a confirmed merge, post the resulting commit and evidence, verify the issue state and report remaining work. Never close an issue simply because a run stopped.
