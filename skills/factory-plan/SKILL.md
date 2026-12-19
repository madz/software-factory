---
name: factory-plan
description: Turn approved behavior into small dependency-aware tasks with criteria, verification methods, risks and evidence. Use before assigning work or after design changes.
license: MIT
---

# Make each promise testable

Require the requested behavior, preview and matching design approval. If absent, return to design. Preserve the user's stopping point. Inspect the current base and test commands. Do not edit production files in this role.

Write the smallest plan that demonstrates the outcome end to end. Give each task a stable ID and record the complete immutable planned sets (`planned_tasks` and `planned_criteria`, matching `tools/check.py` when used) so the completion loop can verify nothing is skipped. Prefer a thin working vertical slice wired to the local backend before adding edge cases. Map every criterion, including failures and holdouts, to at least one row.

| Task and criterion | Wave & depends on | Owner and writable paths | Verification level & seed needs | Observable result | Proof |
| --- | --- | --- | --- | --- | --- |
| T1 · C1 | Wave 1 · none | UI · `src/invoices.ts` | Unit + E2E · seeded active invoice | Undo restores the row and persists after reload | Unit log + `factory-verify` capture |
| T2 · C2 | Wave 2 · T1 | UI · `src/invoices.ts` | Unit + E2E · simulated restore failure | Failed restore keeps row archived and offers Retry | Unit log + `factory-verify` error & recovery capture |

For each risk, state the symptom, mitigation and safe recovery. Include compatibility or migration needs, unaffected invariants to retest and local backend or emulator requirements for `factory-verify`. Mark blocking external inputs. Specify the integrated E2E verification check and the final review baseline. Identify required checks even if a tool is unavailable.

Reject cycles, simultaneous writes to shared files in the same wave, orphan tasks, unspecified ownership and criteria without proof. Split or serialize overlapping work. Hand the complete planned manifest, ready tasks and dependency graph to the coordinator with a concise plan and approved preview summary for the tracking issue. Replan only affected tasks on changes. Preserve completed work with its evidence and state what must be rechecked.
