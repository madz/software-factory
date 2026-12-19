---
name: factory-build
description: Implement an assigned step, add regression tests and verify unit, static and build checks against approved criteria without weakening tests. Hand off integrated live end-to-end verification to factory-verify.
license: MIT
---

# Implement, observe and correct

Require a matching design approval, assigned paths, criterion IDs and an input revision. Confirm the working tree and existing changes. Stop on conflicting edits or a stale baseline. Use the project's documented isolated environment and test data.

1. Find the smallest observable example. For a defect reproduce it first. For changed behavior add a regression test and watch it fail for the intended reason when practical. If automation is infeasible, record the manual baseline and why.
2. Implement only what meets the agreed criterion. Use existing project patterns. Never delete, skip, weaken or hardcode around failing tests or frozen acceptance criteria to turn a check green; if an existing test conflicts with the approved design, stop and escalate to the coordinator.
3. Run the focused test, relevant neighboring tests, static checks (lint/typecheck) and project build, plus a fast local smoke check of the changed surface. Record exact commands, results and limitations. Preserve the user's work.
4. Keep full-stack live E2E verification (booting the integrated app against an isolated local backend/emulator, seeding test data and exercising real flows) for `factory-verify` on the integrated revision. In a multi-task plan, complete and integrate the planned waves before claiming full criterion pass; if working solo without a separate verifier, still execute `factory-verify` on the integrated tree before marking criteria `passed`. Never cite a preview screenshot as live product proof.
5. Fix discrepancies reported by tests, `factory-verify` or `factory-review` and repeat affected checks. Return behavior changes for renewed approval. Identify uncommitted edits by a diff fingerprint or saved copy so a commit ID alone cannot misdescribe the tested tree.

Return one row per observation, including failures and skipped work.

```text
Criterion | revision + local changes | environment | action or command
Expected | observed | passed / failed / unverified | evidence label and location
```

Send the coordinator a concise progress update for the tracking issue at each testable milestone, with labeled results, gaps and the next step. Keep originals private. Review captures for personal details and secrets before making a shareable copy. Report changes, unresolved risks and whether the assignment has stopped writing.
