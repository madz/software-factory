---
name: factory-swarm
description: Assign an approved plan to suitable models or a single assistant. Use for ownership, dependencies, worker retries and integration before review.
license: MIT
---

# Coordinate without conflicting edits

Require the current approved revision, criteria, dependency plan and baseline. If any is absent, return to the coordinator. Only the coordinator integrates or writes to GitHub. Use the same tracking issue across all tasks. Workers return milestone results, safe evidence and blockers to the coordinator. Never open a separate issue per assignment or retry.

1. Inventory actual tools, time, model access, worker allowance and isolation. Use the host's native swarm or subagents only when permitted. Assign work to the run's **chosen models** and effort levels for planning, implementation, and verification and review. If none are recorded, have the coordinator run its model selection step before dispatch. Keep an **independent verifier** with the real runtime for `factory-verify` and an independent reviewer for integrated changes. If a chosen model is unavailable or lacks a needed tool, return to the coordinator to ask the user. Never substitute one silently. Report the models and effort actually used and any gaps. Never move project data to a provider the user did not choose.
2. Maintain one shared board in the run record. Cycle through waves in dependency order: assign ready tasks, integrate their returns, then dispatch the next ready wave until **every planned task** reaches `done` or an explicit `blocked` state. Never stop after an early wave while planned tasks remain. Parallelize independent read-only checks or disjoint changes using fresh-context workers in isolated writable workspaces (such as git worktrees or host-native isolated copies). Give shared files, generated outputs, migrations and shared emulator ports one active owner each. If exclusivity is uncertain, serialize. Without agents use the same board, execute one role at a time and label self-verification and self-review.
3. Post a self-contained brief per worker. Share decisions on the board. Workers report blockers to the coordinator, respect assigned paths and never override a human's edits.

```text
Task / criterion / depends on / attempt 1 or 2 / owner and model
Approved behavior / input SHA / local edits to protect
Allowed paths and environment / excluded areas / resource limit
Check and expected observation / evidence to return
Return done, needs correction or blocked, with files, diff or commit,
actual results, risks, remaining work and confirmation that writing stopped.
```

4. On silence check status. If a writer may still be active, freeze its scope. Do independent work or checkpoint. After confirmed stop, inspect partial output. Allow one retry (maximum **2 attempts**) for a transient interruption or incomplete report, preserving the original task ID; after two failed attempts, either integrate safe partial results yourself if appropriate or mark the task `blocked`. Do not reset attempts on transfer. Separate transient retries from **repair-loop iterations** triggered by failed `factory-verify` or `factory-review` findings: investigate root cause, reopen only the affected task with the exact failing reproduction, and track consecutive stalled iterations (tripping the circuit breaker at **3** consecutive stalls). Never blindly replay a permission denial, conflicting requirement or uncertain external write.
5. Validate results against the brief and input revision. Reject out-of-scope edits and check the diff seal for unexplained deletions, skips or weakening of existing tests. For overlapping changes pause impacted tasks, compare both diffs with the common base, preserve both intentions and ask only if intent conflicts. Integrate in dependency order. Check the final diff against the planned manifest for omissions. Run focused integration checks and hand the integrated revision to `factory-verify` even if individual workers passed separately. A missing return stays unverified.
