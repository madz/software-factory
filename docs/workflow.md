# How Software Factory works

[Back to the README](../README.md) · [Workflow diagram](../README.md#how-software-factory-works)

You describe the result you want and choose where to stop. Your coding assistant acts as the **coordinator**. It keeps the plan, decisions and evidence together as it loops through [ten supporting roles](#how-the-skills-work-together) until every planned item is finished and verified. You can use one assistant for the whole job. You do not need to call each skill yourself.

Installing the pack makes the instructions available. **Work starts when you give the assistant a task.** There is no service running in the background. The assistant can only use the files, tools, permissions and time available in that session.

The examples below follow a fictional billing app. You can [try the clickable preview](../examples/invoice.html), [inspect the proposed change](../examples/pull-request.md) and [see a handoff between assistants](../examples/continuation.md). The screenshots show only the simulation.

[Permissions](#choose-where-to-stop) · [Tracking](#how-issue-tracking-works) · [Preview](#2-try-the-proposed-behavior-before-anyone-builds-it) · [Plan](#3-turn-each-promise-into-a-testable-step) · [Teamwork](#4-divide-the-work-without-overwriting-changes) · [Build](#5-build-and-unit-test-each-slice) · [E2E Verify](#6-boot-seed-and-verify-the-real-app-end-to-end) · [Review](#7-review-the-whole-change-and-fix-problems) · [PR](#8-give-reviewers-one-clear-pull-request) · [Merge](#9-check-whether-the-change-can-merge) · [Final report](#what-you-get-at-the-end)

## Choose where to stop

A **repository** is the project and its history. A **branch** is a separate line of work in that project. A **GitHub issue** records the problem and progress. A **pull request (PR)** shows the proposed code changes so people can review them. **Merging** brings the approved changes into the destination branch. Releasing them to customers may be a separate step.

| Add this to your request | What the assistant can do within your permissions | Where it stops |
| --- | --- | --- |
| `local only` | Inspect the project, prepare a preview, edit local files after approval, run checks and draft text for GitHub | Nothing is published to GitHub |
| `draft only` | Track the work, publish the work branch and open or update a draft PR after review | Leaves the draft for you to inspect |
| `ready only` | Complete the checks needed to mark the PR ready and request required reviews | Before merging |
| `full run` | Follow the whole process, including a merge when authorized and all requirements pass | At a confirmed outcome or a blocker that needs help |

You can narrow the request further. For example, say `Stop after the preview` to decide on the design before committing to a build. Add `no issue tracking` to skip creating or commenting on issues while still allowing other work you explicitly requested. Approving a preview does not expand those permissions.

## 1. Establish the goal and check the project

Suppose someone archived the wrong invoice. Finding it again takes several screens. You want a quick way to recover.

```text
Use Software Factory, draft only. Let people undo an accidental invoice
archive from the invoice list. Keep the existing archive screen working.
```

Before it looks at the project, the assistant checks which AI agents and models work on your machine. It asks which to use for planning, for implementation, and for verification and review. Say `defaults` to accept its suggestions, or name models in your request. Your choices last for that run, including after a handoff. If one stops working, the assistant asks you for a replacement.

The assistant identifies the project, the branch the change should eventually join and any edits already in progress. It reads project instructions, relevant code, tests and existing decisions. It also checks whether it can run the app, access GitHub and use additional assistants. If something is missing, it explains which steps are affected.

It looks for answers in the project before asking you. For non-trivial requests, `factory-grill` runs quick decision-tree rounds presenting unblocked questions (`Q1`, `Q2`, ...) with recommended defaults plus proactive improvement ideas (`I1`, `I2`, ...) grounded in your codebase until you're satisfied (or fast-track with `"accept all defaults"` / `"skip grill"`). Trivial single-label tweaks skip grilling automatically. Settled answers flow straight into `factory-design` so nothing is asked twice.

## How issue tracking works

| You start with | What happens |
| --- | --- |
| A description | The coordinator checks the intended repository, its visibility and existing issues. It reuses a confirmed match or creates one issue before implementation when allowed. You get the link. |
| `42`, `#42` or an issue URL | It confirms the repository, reads the issue, labels, linked decisions and every page of comments, then follows the same thread. If the number could refer to two projects, it asks which one. |
| A continuation prompt | It checks the saved issue and any update that might already have gone through. It resumes the existing task. |
| Missing GitHub access | It explains what is missing, keeps a local draft where appropriate and continues independent work. If a supplied issue is unreadable, it asks for the missing context before relying on it. |

The coordinator posts progress on that same issue when there is something useful to report, such as an approved plan, working behavior, a failed test, a fix, a handoff or a PR link. Each update says what changed, what supports it and what comes next. If GitHub times out, the coordinator checks whether the issue or comment appeared before trying again.

**Example progress update**

> The preview now keeps Retry visible after a failed restore. The [preview screenshot](../examples/proof/retry.png) shows the invoice still archived. We still need to check that a successful retry survives a page refresh in the actual app.

Private notes, sensitive screenshots, credentials and the full handoff stay out of public comments. If an update cannot be posted, the assistant reports it as pending. See the [sample issue and progress comments](../examples/text-run.md) and [tracking procedure](../skills/software-factory/references/issue-tracking.md).

## 2. Try the proposed behavior before anyone builds it

The assistant inspects the project's real theme, layout, navigation chrome and component styles (or CLI/API formats), then makes a self-contained HTML preview that looks and behaves as close as possible to the actual product using fictional data. Download [invoice.html](../examples/invoice.html) and open it in a browser. Try these actions.

1. Select **Archive**, then **Undo**. The same invoice should return.
2. Archive it again and dismiss the message. The invoice should stay archived.
3. Reset the example, select **Simulate one failed restore**, then archive and undo. Check that the error leaves the invoice archived and offers **Retry**. Try again.

![The simulated restore failed. The invoice remains archived and Retry is available.](../examples/proof/retry.png)

You approve a particular version of the preview and the list of expected results. In this example the owner approves version D2, the second design. **Implementation waits for an explicit decision.** You can ask for another version. If you later decide Undo should expire after ten seconds, that changes the agreed behavior and needs a fresh approval. Fixing an error so the app matches D2 calls for another test.

For work without a screen, the preview shows inputs and outcomes. In the [customer import example](../examples/job.html), you can try a missing name, see which row failed and check how many records would be saved after a correction.

## 3. Turn each promise into a testable step

The assistant starts with a short plain-English summary of what will change and in what order, then lists what must happen, who owns each step, what it depends on and how to check it. These observable promises are often called **acceptance criteria**. Here is a short version of the invoice plan.

| What people need | Work and order | How to prove it in the real app |
| --- | --- | --- |
| Undo brings the invoice back | First connect Undo to the existing restore action | Compare the invoice number before and after, then refresh the list |
| Dismiss keeps the invoice archived | Once the message exists, handle dismissal without restoring anything | Dismiss, reload and check the archived list |
| A failed restore offers another try | After the normal flow works, add the failure and retry behavior | Cause one controlled failure, capture the error, retry and verify the invoice returns once |

The plan also covers what could go wrong and what must keep working. Here the old archive screen remains a way to recover an invoice. The assistant includes it in the checks so the shortcut does not break the existing route.

## 4. Divide the work without overwriting changes

The coordinator keeps a list of tasks, owners, files, progress and results. If the tool allows several assistants, one can inspect the restore behavior while another prepares unrelated tests. Only one person or assistant edits the same files at a time. If both tasks need the invoice list, they run in order.

The coordinator gives each task to the model you chose for that kind of work and checks that it has the right tools. For example, the person or assistant checking the interface needs access to a browser. Each helper receives the relevant decisions, allowed files and expected checks. The coordinator combines the work and checks the whole result. It alone posts to GitHub. When the host offers only one model, the assistant performs the roles in sequence and identifies a self-review.

If a helper goes quiet, the coordinator checks whether it is still editing before assigning its files again. It can retry a temporary interruption once after the first attempt stops. A failed test, conflicting edit or missing permission needs investigation. Changing assistants does not reset the retry count.

To see the whole run at once, ask for the [progress board](checks.md#see-the-run-as-a-progress-board). It draws the tasks and their dependencies, and lets you write notes on a task and copy them back to the assistant.

## 5. Build and unit-test each slice

For a bug, the assistant first tries to reproduce it. When practical, it writes a test that fails for the expected reason, makes the smallest relevant change and runs that test again without weakening or deleting existing assertions. It checks nearby behavior, static checks and the project build, cycling through every wave of the locked plan until all planned tasks are done.

## 6. Boot, seed and verify the real app end to end

Once wave changes are integrated, `factory-verify` (ideally in an independent verifier role) validates the real running product against every approved criterion:

- **Backend safety first** — Prefers local Firebase Emulators or local servers, allows an explicitly authorized non-production staging server only with non-destructive synthetic fixtures, and hard-aborts if production endpoints or credentials are active.
- **Real surface, boot and seed** — Starts the local backend first (or checks authorized staging health), polls readiness, launches the app in a **real localhost browser or phone emulator/simulator** (rather than relying solely on headless or script-only automated checks), and seeds deterministic users and fixtures.
- **Live flows and persistence** — Exercises each criterion in a real browser, simulator or CLI, **hard-reloads and verifies persistence in the local backend**, checks error recovery, keyboard/narrow layouts, zero uncaught console or 5xx errors and at least one holdout edge case.
- **Clean teardown & visual proof** — Stops every spawned server and emulator even on failure, then runs `factory-proof` to capture final live screenshots, redact sensitive data, export one self-contained [HTML proof report](../examples/proof-report.html), and share it in chat and on the linked GitHub issue when tracking is enabled. Any failed criterion feeds straight back into the [completion loop](../skills/software-factory/references/completion-loop.md) until fixed (or a 3-strike stall circuit breaker halts and escalates). See the [Firebase Emulator E2E example](../examples/e2e-verify.md).

## 7. Review the whole change and fix problems

When available, a separate reviewer examines the work. The reviewer compares the combined changes with the approved preview, locked plan and `factory-verify` evidence. The review covers incorrect behavior, silently dropped planned items, lost data, permissions, privacy, accessibility, leaked emulator/seed overrides, effects on existing features and test integrity (confirming tests were not deleted, skipped or hardcoded to pass).

Suppose the error message disappears after a failed restore. A reviewer explains how to reproduce it and why the user is stuck. The assistant fixes the message, adds a test for Retry where possible, re-runs `factory-verify` on the updated tree and reviews the revised code before drafting the PR.

A significant unresolved defect or unfinished planned task stops the draft. A missing external check can be disclosed in a draft when it is safe to share, but required evidence must be available before moving forward. An assistant’s review cannot replace a required human approval.

## 8. Give reviewers one clear pull request

The coordinator prepares a [draft like this one](../examples/pull-request.md). It opens with what changes for people and why, then explains the implementation, how to try it, risks and how to undo the change. It links the issue and labels each piece of evidence so a reviewer can tell what it proves.

| Evidence | What a reviewer can conclude |
| --- | --- |
| Approved HTML preview | The owner agreed on these interactions and outcomes |
| Screenshot from the actual app | This state was visible in the tested version |
| Reload and retry test results | The recorded steps produced the reported result in the named environment |
| Automated check on GitHub | That particular check ran on the identified version and returned the stated result |

The assistant checks that links work for reviewers and removes private details from anything it shares. It looks for an existing PR for the same work before creating one, preserves human edits and updates the evidence after fixes. If the remote branch changed unexpectedly, it compares the changes before publishing. With local-only instructions or missing write access, you get the proposed title and body locally.

**Our example ends at a draft** because that is what the request asked for. You can inspect the work before deciding whether it should go further.

## 9. Check whether the change can merge

For an authorized full run, the coordinator checks the current PR, destination, required reviewers, unresolved discussions, conflicts and repository rules. It checks the automated tests and builds GitHub runs on the proposed change, often called **continuous integration (CI)**. It confirms that the results apply to the exact version being considered.

| What the assistant finds | What happens next |
| --- | --- |
| A test fails | Inspect the result, fix the problem if authorized, rerun affected tests and review the changes again |
| Approval is missing or someone requested changes | Request the required decision when allowed and wait for it |
| A required result is missing, skipped, cancelled or out of date | Hold the merge until the requirement is satisfied or confirmed inapplicable |
| Someone changes the code or destination branch | Compare the changes, refresh the affected evidence and check approvals again |
| The project uses a merge queue | Join the queue when allowed and report **queued** until GitHub confirms the result |
| Everything passes and merging is authorized | Check the version one last time, use the repository’s permitted merge method and confirm the result |

If the assistant cannot see the rules or keep watching, it reports what is pending and how to resume. It never bypasses protections or counts a queued change as merged.

## What you get at the end

The final report covers the request, decisions, plan, changes, checks, review findings, fixes, evidence and remaining work. It includes the actual issue and PR links when available, any progress update still waiting to be posted and the confirmed merge result when applicable. It identifies who needs to do what next.

For example, if the session ended after testing only the invoice preview, a useful report would say the following.

> **Preview tested. Product verification pending.** Undo, Dismiss and Retry worked in the simulated list. The [failed restore capture](../examples/proof/retry.png) shows the recovery option. We still need to run the real app and verify that restoring the invoice survives a reload. No PR has been opened. The next step is to start the app with test data.

## Running out of context?

You can ask for a handoff at any point, including before a usage limit.

```text
Prepare a handoff to Codex now. Give me one prompt to paste, the exact stopping point, the remaining plan and a checklist of files to carry over.
```

The coordinator keeps a private progress record and refreshes it after meaningful steps. When it sees a limit warning or expects the next step will not fit, it pauses and prepares a continuation before starting more work. A provider may hide its limits or cut off the session suddenly. In that case, use the last saved checkpoint.

1. **Get the handoff.** The assistant returns a message to paste and, when possible, saves it in `CONTINUE.md`. It includes the goal, approved preview, decisions, plan, last verified result, unfinished edits, active helpers, issue and PR status, pending actions and the first safe step.
2. **Bring the right files.** If both assistants can see the same working folder, the prompt may be enough. On another machine or in ChatGPT, attach the reviewed files the next assistant needs, including new files and edits you haven’t committed. A path alone cannot transfer a file. You choose what to share.
3. **Resume carefully.** The receiving assistant checks the actual files, permissions, approvals and GitHub status. If creating a draft timed out, it first looks for that draft. It preserves newer edits, reuses the same issue and resumes the first unfinished step it can safely complete.

See [filled-in handoffs from Claude Code to Codex and ChatGPT](../examples/continuation.md). The switch is manual. Software Factory sends project files to another provider only if you chose that provider’s agent for part of the run.

## How the skills work together

| Skill | What it returns |
| --- | --- |
| [software-factory](../skills/software-factory/SKILL.md) | Your model choices, one tracking issue, completion-loop control, progress comments, checkpoints and a final report |
| [factory-grill](../skills/factory-grill/SKILL.md) | Codebase-grounded decision rounds (`Q` with defaults + `I` improvement ideas) and an Agreed Decision Brief |
| [factory-design](../skills/factory-design/SKILL.md) | Issue context, focused questions, frozen acceptance criteria, clickable HTML and an explicit decision |
| [factory-plan](../skills/factory-plan/SKILL.md) | Immutable task and criterion manifest with dependencies, risks, seed needs, ownership and proof |
| [factory-swarm](../skills/factory-swarm/SKILL.md) | Wave-cycled isolated assignments or sequential execution, diff-seal validation and bounded retries |
| [factory-build](../skills/factory-build/SKILL.md) | Implemented changes with regression, unit, static and build checks without test weakening |
| [factory-verify](../skills/factory-verify/SKILL.md) | Live E2E verification in a real localhost browser or phone emulator/simulator connected to a local emulator/server or authorized staging, holdout checks, teardown confirmation and sanitized proof |
| [factory-proof](../skills/factory-proof/SKILL.md) | Final live E2E screenshots, redaction gate, self-contained HTML proof report and sharing to chat and linked GitHub issue |
| [factory-review](../skills/factory-review/SKILL.md) | Behavior, security, completeness and anti-gaming findings, fixes and retest results for the integrated revision |
| [factory-pr](../skills/factory-pr/SKILL.md) | One readable draft linked back to its tracking issue with labeled unit, E2E and preview evidence |
| [factory-merge](../skills/factory-merge/SKILL.md) | A verified decision to wait, correct, queue or merge the reviewed commit |

Each role passes its results to the coordinator. You can also call a supporting skill directly. For example, asking `factory-pr` for a draft still requires the approved design, the reviewed changes and the evidence gathered so far. The single ZIP and Markdown guide include the same role instructions in one place.

## See an example

- [Undo an invoice archive](../examples/issue-run.md) follows a fictional issue through design and verification. Compare the [archived](../examples/proof/archived.png), [restored](../examples/proof/restored.png) and [failed](../examples/proof/retry.png) states of the preview.
- [Reject an incomplete customer import](../examples/text-run.md) starts with a plain request and shows progress comments with evidence, including a blocked test.
- [Sample PR](../examples/pull-request.md) shows how to distinguish what reviewers can try now from what still needs testing.
- [Booted E2E verification](../examples/e2e-verify.md) walks through a `factory-verify` run against a web app wired to Firebase Emulator Suite.
- [Visual HTML proof report](../examples/proof-report.html) shows a self-contained `factory-proof` artifact with inline screenshot proof.

Download [invoice.html](../examples/invoice.html) or [job.html](../examples/job.html) and open it locally. Neither example uses a server or uploads data.
