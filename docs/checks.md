# Optional offline checks

Use Python 3.11 or newer from a checkout. No third-party packages. Try the **fictional, passing** [snapshot](../examples/snapshot.json).

```sh
python3 tools/check.py check-run examples/snapshot.json
python3 tools/check.py check-merge examples/snapshot.json
```

For real work, create a separate private JSON file with **actual** values. Never publish it. The commands read one file. They do not inspect Git, contact GitHub, start agents or grant permission. A consistent snapshot only says the supplied fields agree. Evidence content, source authenticity, completeness, authority, branch rules, pending deployments and current state need a live review.

## Record format

Use UTF-8 JSON. Name every required field as in the example. Do not supply guessed values. Missing data must stop the decision. Extra fields are ignored.

| Fields | Meaning and manual equivalent |
| --- | --- |
| `scope`, `base`, `head` | Use local, draft, ready or full. Record the reviewed base and head as full lowercase 40-character commit IDs. Recheck local diffs separately. |
| `design`, `approval` | Design revision and preview location, matching revision, a named approver, decision reference and boolean approved. Verify the underlying decision. |
| `assignments` | Nonempty list of write tasks with unique IDs, owner, literal relative paths using forward slashes, positive integer wave, attempt 1 or 2 and state done. Only simultaneous tasks share a wave. Paths are compared case-insensitively and include descendants. Check aliases and shared resources manually. |
| `criteria` | Nonempty list with unique IDs, associated task ID, result passed, tested head and nonempty evidence reference. Compare against all approved criteria, not just those entered. |
| `pr` | Required only for check-merge. Use full scope, open state, draft false, conflicts false, blocking_threads zero, evidence_shared true. Confirm live identity, target and approval independently. |
| `pr.head`, `pr.base`, `pr.checked_head` | Current source and target must match the reviewed pair. Only record the source revision covered by CI after confirming the relationship to any merge group or test commit. |
| `pr.review_required`, `pr.review` | Boolean and approved, or false and not_required if policy permits. Never use not_required for a pending or negative review. |
| `pr.policy_known`, `pr.required_checks`, `pr.checks` | Set true only after inspecting effective policy. List distinct expected identities and map each to its actual result. Include the provider in names where necessary. Only success satisfies a required check. An empty list requires explicit confirmation from live rules. Extra nonrequired results still need human or assistant review. |

**Exit codes.** 0 means internally consistent, 1 means incomplete or blocked and 2 means invalid invocation, file, JSON or field type. Change the example's PR head in a private copy and the merge check should exit 1. Never edit a snapshot just to make it pass. Fix the underlying issue and refresh it.

A host without Python can perform the same comparisons from the table and skill text. A host without a way to check live rules must stop before merging either way.
