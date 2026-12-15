---
name: factory-build
description: Implement an assigned step and verify actual behavior against approved criteria and a clickable mockup. Use again on the integrated revision.
license: MIT
---

# Implement, observe and correct

Require a matching design approval, assigned paths, criterion IDs and an input revision. Confirm the working tree and existing changes. Stop on conflicting edits or a stale baseline. Use the project's documented isolated environment and test data.

1. Find the smallest observable example. For a defect reproduce it first. For changed behavior add a regression test and watch it fail for the intended reason when practical. If automation is infeasible, record the manual baseline and why.
2. Implement only what meets the agreed criterion. Use existing project patterns. Run the focused check, relevant neighboring tests, static checks and build. Record commands, results and limitations. Preserve the user's work.
3. Exercise the actual integrated product. On web, open the changed page, check keyboard and narrow layouts, perform the primary interaction, reload and test recovery. On mobile, use the intended emulator, simulator or device and verify back, retry and state restoration where relevant. For jobs, APIs or CLIs use controlled inputs and observe output, error and persistent state.
4. Compare against the approved HTML and each criterion. Capture labeled screenshots of key visual states. For other work preserve a short transcript or sanitized log. A preview screenshot demonstrates proposed behavior only. Record missing environments and block dependent claims. Never invent results.
5. Fix discrepancies and repeat affected checks. Return behavior changes for renewed approval. Verify the combined revision after integration. Identify uncommitted edits by a diff fingerprint or saved copy so a commit ID alone cannot misdescribe the tested tree.

Return one row per observation, including failures and skipped work.

```text
Criterion | revision + local changes | environment | action or command
Expected | observed | passed / failed / unverified | evidence label and location
```

Send the coordinator a concise progress update for the tracking issue at each testable milestone, with labeled results, gaps and the next step. Keep originals private. Review captures for personal details and secrets before making a shareable copy. Report changes, unresolved risks and whether the assignment has stopped writing.
