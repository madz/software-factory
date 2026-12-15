---
name: factory-plan
description: Turn approved behavior into small dependency-aware tasks with criteria, verification methods, risks and evidence. Use before assigning work or after design changes.
license: MIT
---

# Make each promise testable

Require the requested behavior, preview and matching design approval. If absent, return to design. Preserve the user's stopping point. Inspect the current base and test commands. Do not edit production files in this role.

Write the smallest plan that demonstrates the outcome end to end. Give each task a stable ID. Prefer a thin working flow before adding edge cases. Map every criterion, including failures, to at least one row.

| Task and criterion | Prerequisites | Owner and writable paths | Observable result | Environment and check | Proof |
| --- | --- | --- | --- | --- | --- |
| T1 · C1 | Existing archive action | UI · invoice list | Undo restores the row | Browser · archive, undo, refresh | Before and after captures |
| T2 · C2 | T1 | UI · same files, later | Failed restore offers Retry | Simulated service failure then success | Test log and error screenshot |

For each risk, state the symptom, mitigation and safe recovery. Include compatibility or migration needs and unaffected behavior to retest. Mark blocking external inputs. Specify the integration check and the final review baseline. Identify required checks even if a tool is unavailable.

Reject cycles, simultaneous writes to shared files, unspecified ownership and criteria without proof. Split or serialize overlapping work. Hand ready tasks and the dependency graph to the coordinator with a concise plan and approved preview summary for the tracking issue. Replan only affected tasks on changes. Preserve completed work with its evidence and state what must be rechecked.
