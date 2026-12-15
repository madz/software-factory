---
name: factory-swarm
description: Assign an approved plan to suitable models or a single assistant. Use for ownership, dependencies, worker retries and integration before review.
license: MIT
---

# Coordinate without conflicting edits

Require the current approved revision, criteria, dependency plan and baseline. If any is absent, return to the coordinator. Only the coordinator integrates or writes to GitHub. Use the same tracking issue across all tasks. Workers return milestone results, safe evidence and blockers to the coordinator. Never open a separate issue per assignment or retry.

1. Inventory actual tools, time, model access, worker allowance and isolation. Use the host's native swarm or subagents only when permitted. Pick a reasoning-capable planner for ambiguous contracts, a toolchain-capable implementer for narrow work, a verifier with the real runtime and an independent reviewer for integrated changes. Prefer the current model where selection is unavailable. Report actual choices and gaps. Never move project data to another provider on your own.
2. Maintain one shared board in the run record. Assign only ready tasks. Parallelize independent read-only checks or disjoint changes with isolated writable copies. Give shared files, generated outputs, migrations and shared environments one active owner each. If exclusivity is uncertain, serialize. Without agents use the same board, execute one role at a time and label self-review.
3. Post a self-contained brief per worker. Share decisions on the board. Workers report blockers to the coordinator, respect assigned paths and never override a human's edits.

```text
Task / criterion / depends on / attempt 1 or 2 / owner and model
Approved behavior / input SHA / local edits to protect
Allowed paths and environment / excluded areas / resource limit
Check and expected observation / evidence to return
Return done, needs correction or blocked, with files, diff or commit,
actual results, risks, remaining work and confirmation that writing stopped.
```

4. On silence check status. If a writer may still be active, freeze its scope. Do independent work or checkpoint. After confirmed stop, inspect partial output. Allow one retry for a transient interruption or incomplete report, preserving the original task ID. A permission denial, failed assertion, conflicting requirement or uncertain external write needs investigation, never blind replay. After two attempts, integrate safe partial results yourself if appropriate or block. Do not reset attempts on transfer.
5. Validate results against the brief and input revision. Reject out-of-scope edits. For overlapping changes pause impacted tasks, compare both diffs with the common base, preserve both intentions and ask only if intent conflicts. Integrate in dependency order. Check the final diff for omissions. Run the build role on the integrated result even if workers passed separately. A missing return stays unverified.
