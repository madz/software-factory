---
name: factory-plan
description: Turn approved behavior into small dependency-aware tasks with criteria, verification methods, risks and evidence. Use before assigning work or after design changes.
license: MIT
---

# Make each promise testable

Require the requested behavior, preview and matching design approval (plus any Agreed Decision Brief from `factory-grill`). If absent, return to design. Preserve the user's stopping point. Inspect the current base and test commands. Do not edit production files in this role. If the user asks to stress-test or grill the plan before building, invoke `factory-grill` and incorporate settled changes before locking the manifest.

Write the smallest plan that demonstrates the outcome end to end. **Always open every plan and replan with a Plain-English Summary** right before the technical task table so the user understands the plan immediately without asking for a translation:

```markdown
## Plain-English Summary
- **What changes for people:** [Outcome in everyday words, no code jargon.]
- **Order of work:** [Thin end-to-end steps in sequence.]
- **What gets tested live:** [Real flow, persistence and visual proof checks.]
- **What stays safe:** [Unchanged behavior and local-only test isolation.]
```

Give each task a stable ID and record the complete immutable planned sets (`planned_tasks` and `planned_criteria`, matching `tools/check.py` when used) so the completion loop can verify nothing is skipped. Prefer a thin working vertical slice wired to the local backend before adding edge cases. Map every criterion, including failures and holdouts, to at least one row.

| Task and criterion | Wave & depends on | Owner and writable paths | Execution surface, backend & seed needs | Observable result | Proof |
| --- | --- | --- | --- | --- | --- |
| T1 · C1 | Wave 1 · none | UI · `src/invoices.ts` | Real localhost browser + local Firebase Emulator · seeded active invoice | Undo restores the row and persists after reload | Unit log + `factory-verify` / `factory-proof` capture |
| T2 · C2 | Wave 2 · T1 | UI · `src/invoices.ts` | Real localhost browser (or phone emulator) + local emulator/authorized staging · simulated restore failure | Failed restore keeps row archived and offers Retry | Unit log + `factory-verify` error & recovery capture |

For each risk, state the symptom, mitigation and safe recovery. Include compatibility or migration needs, unaffected invariants to retest, the real execution surface (localhost browser or phone emulator/simulator—never headless/script-only alone) and the backend target (local Firebase Emulator, local server or explicitly authorized staging server) for `factory-verify`. Mark blocking external inputs. Specify the integrated E2E verification check and the final review baseline. Identify required checks even if a tool is unavailable.

Reject cycles, simultaneous writes to shared files in the same wave, orphan tasks, unspecified ownership and criteria without proof. Split or serialize overlapping work. Hand the Plain-English Summary, complete planned manifest, ready tasks and dependency graph to the coordinator with the approved preview summary for the tracking issue. Replan only affected tasks on changes, refreshing the Plain-English Summary while preserving completed work with its evidence and stating what must be rechecked.
