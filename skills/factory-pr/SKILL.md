---
name: factory-pr
description: Prepare or update one reviewed pull request draft with user impact, evidence and an optional issue link. Use after internal code review and again when proof changes.
license: MIT
---

# Prepare one useful draft

Require design approval, a known base and head, completed internal review and no unresolved significant finding. Return unresolved defects to the owner. Missing external verification can be explained in a draft. A local-only run or missing write access returns a complete local title and body. Only the authorized coordinator publishes.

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

Include real commands or steps, test counts, the approved preview and labeled screenshots, logs or traces where useful. Distinguish demonstrations from tests. Use links reviewers can access at the tested revision. Check each link. Exclude local paths, restricted materials, credentials and personal data. A redacted excerpt plus steps can replace a file only if it proves the same thing. Keep the draft local if publication itself is unsafe. A missing mandatory artifact blocks promotion.

Use an issue URL for a reference. Only use `Closes OWNER/REPO#42` if the change fully resolves the issue, closure is intended and the base is the repository default. No issue means omit the linkage.

## Publish and reconcile

1. Confirm target, remote, base, authorized scope and current branch. Review exactly what will be pushed. Never include unrelated edits or push to the protected base. Checkpoint before and after writes.
2. Find a matching PR by destination repository and base, source repository and head branch. Verify the actual revision. If already merged, report it. If closed, ambiguous or mismatched, stop for reconciliation. If none exists after a reliable query, publish the authorized branch and create one draft.
3. For an existing PR read the latest body. Preserve its state and all human text. Replace only your unique marker block after confirming it matches your last version. If no markers exist, append once if safe. If markers repeat, contents changed unexpectedly or a concurrent edit is possible, reconcile before writing. Skip identical updates. Never erase a person's changes.
4. If a write times out, inspect live state before retrying. Confirm the URL, body and head. Respect draft-only instructions. If an existing PR is already ready, never silently demote it or claim it is a draft.
5. With authorization, complete local proof and review, mark ready and request the required reviews so ready-only checks can run. If blocked, state who must act. Record the URL, actual state, review requests and next action. Return to review after new commits.
