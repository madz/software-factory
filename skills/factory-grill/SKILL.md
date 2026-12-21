---
name: factory-grill
description: Use before factory-design, after factory-plan, or standalone when the user wants to stress-test an idea, issue or plan through structured decision-tree clarification rounds with concrete recommended defaults and proactive improvement ideas until satisfied.
license: MIT
---

# Stress-test the idea and plan before building

Interview the user in crisp, codebase-grounded rounds until every material decision is settled and the user confirms they are satisfied. Do not edit production files, open PRs or start implementation in this role.

## 1. Ground in real repository facts first

Before asking Round 1, inspect the target repository, project instructions, relevant code, existing UI/theme conventions, data model, tests and any linked GitHub issue (including all comment pages). Use a read-only research subagent when available.

- **Finding facts is your job, never the user's.** Never ask the user anything you can verify by reading the codebase or issue history.
- If a background lookup is still running, only hold questions downstream of that lookup; ask the rest of the current frontier immediately.

## 2. Bypass trivial tasks and honor fast-track shortcuts

- **Trivial-task bypass or upfront skip**: If the request is already unambiguous and low-risk (for example a single label or copy tweak with zero architectural trade-offs), or if the user starts with `"skip grill"`, state briefly that grilling is bypassed and hand straight to `factory-design` (no separate brief required).
- **Fast-track anytime**: If the user replies `"accept all defaults"`, `"yes to all"`, `"good enough, move to preview"` or `"skip grill"` after a round, stop grilling immediately. Lock every displayed `Recommended` default, treat unmentioned optional `I` items as **excluded** unless explicitly picked, explicitly list any unasked downstream defaults being carried forward (so `factory-design` surfaces them clearly in its preview for final approval), and emit the Agreed Decision Brief below.

## 3. Run decision-tree frontier rounds

Map open decisions as a dependency tree. Each round asks **only the frontier**—decisions whose prerequisites are already settled. Never ask a question in the same round as another open question it depends on.

- Cap each round at **up to 5 focused questions (`Q1`..`Qn`)** so the user can review and reply in under a minute.
- Word every `Q` in plain English as a confirmable default (`"Should we [recommended choice], or [alternative]?"`) with a concrete **Recommended** line so `"yes"` unambiguously accepts it.
- Include **1–3 proactive improvement ideas (`I1`..`Ik`)** grounded in this codebase—such as better UX, edge-case protection, simpler architecture, safer migrations, stronger E2E testability or cutting unnecessary scope—each tagged with `(Impact / Effort)` so the user can pick them individually (for example `"yes to all Qs, include I1, skip I2"`).

Use this round format:

```markdown
### Decisions needed (Round 1)
**Q1 · [Short title]:** Should we [recommended choice], or [alternative]?
- **Recommended:** [Concrete default choice and why it fits this codebase.]

**Q2 · [Short title]:** Should we [recommended choice], or [alternative]?
- **Recommended:** [Concrete default choice and why.]

### Suggested improvements (optional)
**I1 · [Short title]** *(High impact / Low effort)* — [Concrete improvement grounded in this codebase.]
```

Wait for the user's answers before starting the next round. Recompute the frontier from settled decisions and repeat until the frontier is empty and the user confirms they are satisfied.

## 4. Hand off an Agreed Decision Brief

Do not advance until the user confirms satisfaction (or invokes a fast-track or trivial/skip bypass). Return a concise plain-English **Agreed Decision Brief**:

- **Settled decisions**: what was decided and why (including any fast-tracked or carried-forward defaults).
- **Accepted improvements**: which `I` items are in scope.
- **Explicit non-goals & deferred ideas**: what was ruled out or left unpicked so scope does not creep later.
- **Edge cases & E2E scenarios**: key failure, permission or persistence cases to cover in `factory-design`, `factory-plan` and `factory-verify`.

In a Software Factory run, pass this brief to the coordinator, `factory-design` (which reuses settled decisions without re-asking them) and `factory-plan`. When invoked after `factory-plan`, route any scope or behavior change back through `factory-design` for renewed criteria/mockup approval before replanning; trigger a targeted replan in `factory-plan` only for non-behavioral task or ordering adjustments. When invoked standalone outside a Software Factory run, return the Agreed Decision Brief directly to the user.
