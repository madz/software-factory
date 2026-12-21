---
name: factory-review
description: Review the integrated change against the approved behavior and repository standards. Use before a draft PR and after fixes, new commits or CI feedback.
license: MIT
---

# Review the integrated change

Require the approved design, frozen acceptance map, complete planned task list, baseline, current head, full diff including intended uncommitted files, `factory-verify` record and `factory-proof` HTML report record. If the baseline is missing or stale, reconcile it first. Use an independent reviewer if available. Label self-review honestly. It never substitutes for a required human.

- **Behavior & completeness.** Trace every planned task and every frozen criterion through the actual diff and observed `factory-verify` results. Reject silently dropped, deferred or unimplemented planned items. Check visual and layout parity with the approved product-matched preview, normal and failure paths, persistence across reload, accessibility, preserved user data, unexpected side effects and changes outside scope.
- **Engineering & isolation.** Review correctness, regressions, maintainability, concurrency, compatibility and test quality. Check that the change preserves project security and privacy requirements, including appropriate permissions, dependency policy, redaction of sensitive output and zero leaked emulator hosts, test credentials or seed hooks in production code paths. Use the project's prescribed checks.
- **Evidence & anti-gaming.** Read `factory-verify` results and the `factory-proof` HTML report for the exact integrated revision (confirming real localhost browser or phone emulator/simulator execution rather than headless/script-only substitution, local backend or explicitly authorized staging safety with zero production writes, seeding, clean teardown/fixture cleanup, live capture rather than preview mockup, and zero leaked secrets/PII or local paths). Inspect test diffs to confirm tests would catch the original failure and were not deleted, skipped, weakened or hardcoded to fixture values. Reproduce consequential findings where possible. Separate confirmed defects from questions.

For each finding record severity, location, user effect, evidence, resolution and retest. Block on material correctness, security, privacy or data risks, unredacted proof artifacts, test tampering and unmet planned tasks or criteria. Resolve significant issues with a regression test where possible, then loop through `factory-build`, `factory-verify`, `factory-proof` and re-review on the updated integrated diff until zero blocking findings remain (or the stall circuit breaker trips). Explain any remaining minor issue and owner. Scope changes return to design.

On CI failure, identify the job and revision, inspect the relevant log, distinguish a reproducible defect from an infrastructure failure and report unreadable external results. Fix authorized defects, re-run `factory-verify` where affected and repeat review. Read all feedback and unresolved threads, reconcile conflicting requests and track decisions. Never close a thread merely to clear a gate.

Return the reviewed base and head, open findings and evidence gaps. Give the coordinator an issue-safe summary of fixes and actual retest results. A safe draft can explain missing external verification. Keep it in draft until all required proof is available.
