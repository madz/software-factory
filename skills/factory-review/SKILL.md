---
name: factory-review
description: Review the integrated change against the approved behavior and repository standards. Use before a draft PR and after fixes, new commits or CI feedback.
license: MIT
---

# Review the integrated change

Require the approved design, acceptance map, baseline, current head, full diff including intended uncommitted files and verification record. If the baseline is missing or stale, reconcile it first. Use an independent reviewer if available. Label self-review honestly. It never substitutes for a required human.

- **Behavior.** Trace every criterion through the actual diff and observed result. Check normal and failure paths, accessibility, preserved user data, unexpected side effects and changes outside scope.
- **Engineering.** Review correctness, regressions, maintainability, concurrency, compatibility and test quality. Check that the change preserves project security and privacy requirements, including appropriate permissions, dependency policy and redaction of sensitive output. Use the project's prescribed checks.
- **Evidence.** Read results for the integrated revision. Check whether tests would detect the original failure. Reproduce consequential findings where possible. Separate confirmed defects from questions.

For each finding record severity, location, user effect, evidence, resolution and retest. Block on material correctness, security, privacy or data risks and unmet criteria. Resolve significant issues with a regression test where possible. Rerun the affected checks and inspect the resulting diff again. Explain any remaining minor issue and owner. Scope changes return to design.

On CI failure, identify the job and revision, inspect the relevant log, distinguish a reproducible defect from an infrastructure failure and report unreadable external results. Fix authorized defects and repeat review. Read all feedback and unresolved threads, reconcile conflicting requests and track decisions. Never close a thread merely to clear a gate.

Return the reviewed base and head, open findings and evidence gaps. Give the coordinator an issue-safe summary of fixes and actual retest results. A safe draft can explain missing external verification. Keep it in draft until all required proof is available.
