# Software Factory

Turn a task or a GitHub issue into a reviewed pull request. Approve the behavior in a clickable HTML preview, verify the real change, and carry unfinished work to another assistant without starting over.

[Install or update](#install-or-update-software-factory) · [Try a prompt](#start-in-one-minute) · [How it works](#how-software-factory-works) · [Switch assistants](#running-out-of-context) · [Uninstall](#uninstall-software-factory)

<a name="how-to-install-software-factory"></a>
<a name="how-to-update-software-factory"></a>

## Install or update Software Factory

**Run the same command to install or update.** Pick your tool and paste one line into a macOS or Linux terminal with `curl` and Python 3. No GitHub login is needed. You can also [install manually](#manual-installation).

Choose **Global** to use the skills across all your projects, or **Project** for one repository. Run a global command from any folder and a project command from the project root.

Antigravity and Codex share the same skills directory. If you use both, run one command for your chosen scope.

### Antigravity

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity
```

<details>
<summary>Antigravity only · Global installation in ~/.gemini/config/skills/</summary>

If your installation uses this folder, run this command for both installs and updates.

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --gemini
```

</details>

### Codex

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex
```

### Claude Code

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code --global
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code
```

After installing the pack in any of these tools, start a new session and try `Use Software Factory, local only. Add an Undo action.`

### ChatGPT

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - chatgpt
```

ChatGPT uses a workspace upload. The command prints the path to the new ZIP. Keep it zipped and upload it in [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) under **Plugins → Skills → Add → Upload**. Save any customizations first and keep one active copy. For a managed skill, ask its owner to update it.

### Other assistants

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - markdown
```

For reuse across chats, save the Markdown guide in your assistant’s instructions if supported. Otherwise, attach it in a fresh chat. Both download commands save a new copy under `~/Downloads/`.

<details>
<summary>How updates and backups work</summary>

Each command runs a [pinned installer](https://github.com/madz/software-factory/blob/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py) that verifies the SHA-256 checksum published with the [latest release](https://github.com/madz/software-factory/releases/latest). The version of the skill pack updates independently of the installer.

The installer checks all eight skill folders. It skips an identical pack and stops on a partial installation or linked skill folders. Before replacing a pack, it saves the previous eight folders under `~/.local/state/software-factory/` and prints the backup path. Other skills stay in place. Reapply local edits from the backup as needed.

To roll back, move the new eight folders aside and restore the eight folders from the printed path. Open a new session.

</details>

### Manual installation

For Windows or a setup without scripts, choose one download.

- **Antigravity, Codex or Claude Code** — [Unzip the pack](https://github.com/madz/software-factory/releases/latest/download/software-factory-pack.zip). Back up any previous Software Factory folders outside the skills directory. Copy all eight folders directly into `.agents/skills/` or, for Claude Code, `.claude/skills/`. Create the destination if needed and leave unrelated skills in place.
- **ChatGPT** — [Download the ZIP](https://github.com/madz/software-factory/releases/latest/download/software-factory.zip) and follow the [upload step](#chatgpt).
- **Other assistants** — [Download the Markdown guide](https://github.com/madz/software-factory/releases/latest/download/software-factory.md) and attach or paste it.

See [provider setup and example prompts](docs/providers.md) for more details.

## Start in one minute

Try one prompt at a time. A plain task starts a tracking issue when GitHub writes are available. To try the workflow without publishing anything, use the local-only example.

```text
Use Software Factory to reject customer imports with missing names. Stop at a draft PR.
```

```text
Use Software Factory, local only. Let people undo an accidental invoice archive.
```

```text
Use Software Factory on #42 in the current repository. Stop at a draft PR.
```

```text
Use Software Factory on https://github.com/OWNER/REPO/issues/42. Stop when ready for review.
```

```text
Run the full Software Factory workflow for the task below. Merge when all requirements pass and repository rules permit it.
```

Replace the sample issue with your own or add your task to the last prompt.

## How Software Factory works

You describe the result you want and choose where to stop. Your coding assistant acts as the **coordinator**. It keeps the plan, decisions and evidence together as it works through [seven supporting roles](#how-the-skills-work-together). You can use one assistant for the whole job. You do not need to call each skill yourself.

Installing the pack makes the instructions available. **Work starts when you give the assistant a task.** There is no service running in the background. The assistant can only use the files, tools, permissions and time available in that session.

The examples below follow a fictional billing app. You can [try the clickable preview](examples/invoice.html), [inspect the proposed change](examples/pull-request.md) and [see a handoff between assistants](examples/continuation.md). The screenshots show only the simulation.

[Permissions](#choose-where-to-stop) · [Tracking](#how-issue-tracking-works) · [Preview](#2-try-the-proposed-behavior-before-anyone-builds-it) · [Plan](#3-turn-each-promise-into-a-testable-step) · [Teamwork](#4-divide-the-work-without-overwriting-changes) · [Testing](#5-build-the-change-and-try-it-in-the-real-product) · [Review](#6-review-the-whole-change-and-fix-problems) · [PR](#7-give-reviewers-one-clear-pull-request) · [Merge](#8-check-whether-the-change-can-merge) · [Final report](#what-you-get-at-the-end)

### Choose where to stop

A **repository** is the project and its history. A **branch** is a separate line of work in that project. A **GitHub issue** records the problem and progress. A **pull request (PR)** shows the proposed code changes so people can review them. **Merging** brings the approved changes into the destination branch. Releasing them to customers may be a separate step.

| Add this to your request | What the assistant can do within your permissions | Where it stops |
| --- | --- | --- |
| `local only` | Inspect the project, prepare a preview, edit local files after approval, run checks and draft text for GitHub | Nothing is published to GitHub |
| `draft only` | Track the work, publish the work branch and open or update a draft PR after review | Leaves the draft for you to inspect |
| `ready only` | Complete the checks needed to mark the PR ready and request required reviews | Before merging |
| `full run` | Follow the whole process, including a merge when authorized and all requirements pass | At a confirmed outcome or a blocker that needs help |

You can narrow the request further. For example, say `Stop after the preview` to decide on the design before committing to a build. Add `no issue tracking` to skip creating or commenting on issues while still allowing other work you explicitly requested. Approving a preview does not expand those permissions.

### 1. Establish the goal and check the project

Suppose someone archived the wrong invoice. Finding it again takes several screens. You want a quick way to recover.

```text
Use Software Factory, draft only. Let people undo an accidental invoice
archive from the invoice list. Keep the existing archive screen working.
```

The assistant identifies the project, the branch the change should eventually join and any edits already in progress. It reads project instructions, relevant code, tests and existing decisions. It also checks whether it can run the app, access GitHub and use additional assistants. If something is missing, it explains which steps are affected.

It looks for answers in the project before asking you. For example, a comment might already say that **Undo** must stay visible until dismissed. A useful remaining question is “If restoring the invoice fails, should the person be able to retry from the list?” Your answer changes what gets built and tested.

### How issue tracking works

| You start with | What happens |
| --- | --- |
| A description | The coordinator checks the intended repository, its visibility and existing issues. It reuses a confirmed match or creates one issue before implementation when allowed. You get the link. |
| `42`, `#42` or an issue URL | It confirms the repository, reads the issue, labels, linked decisions and every page of comments, then follows the same thread. If the number could refer to two projects, it asks which one. |
| A continuation prompt | It checks the saved issue and any update that might already have gone through. It resumes the existing task. |
| Missing GitHub access | It explains what is missing, keeps a local draft where appropriate and continues independent work. If a supplied issue is unreadable, it asks for the missing context before relying on it. |

The coordinator posts progress on that same issue when there is something useful to report, such as an approved plan, working behavior, a failed test, a fix, a handoff or a PR link. Each update says what changed, what supports it and what comes next. If GitHub times out, the coordinator checks whether the issue or comment appeared before trying again.

**Example progress update**

> The preview now keeps Retry visible after a failed restore. The [preview screenshot](examples/proof/retry.png) shows the invoice still archived. We still need to check that a successful retry survives a page refresh in the actual app.

Private notes, sensitive screenshots, credentials and the full handoff stay out of public comments. If an update cannot be posted, the assistant reports it as pending. See the [sample issue and progress comments](examples/text-run.md) and [tracking procedure](skills/software-factory/references/issue-tracking.md).

### 2. Try the proposed behavior before anyone builds it

The assistant makes a self-contained HTML preview with fictional data. Download [invoice.html](examples/invoice.html) and open it in a browser. Try these actions.

1. Select **Archive**, then **Undo**. The same invoice should return.
2. Archive it again and dismiss the message. The invoice should stay archived.
3. Reset the example, select **Simulate one failed restore**, then archive and undo. Check that the error leaves the invoice archived and offers **Retry**. Try again.

![The simulated restore failed. The invoice remains archived and Retry is available.](examples/proof/retry.png)

You approve a particular version of the preview and the list of expected results. In this example the owner approves version D2, the second design. **Implementation waits for an explicit decision.** You can ask for another version. If you later decide Undo should expire after ten seconds, that changes the agreed behavior and needs a fresh approval. Fixing an error so the app matches D2 calls for another test.

For work without a screen, the preview shows inputs and outcomes. In the [customer import example](examples/job.html), you can try a missing name, see which row failed and check how many records would be saved after a correction.

### 3. Turn each promise into a testable step

The assistant lists what must happen, who owns each step, what it depends on and how to check it. These observable promises are often called **acceptance criteria**. Here is a short version of the invoice plan.

| What people need | Work and order | How to prove it in the real app |
| --- | --- | --- |
| Undo brings the invoice back | First connect Undo to the existing restore action | Compare the invoice number before and after, then refresh the list |
| Dismiss keeps the invoice archived | Once the message exists, handle dismissal without restoring anything | Dismiss, reload and check the archived list |
| A failed restore offers another try | After the normal flow works, add the failure and retry behavior | Cause one controlled failure, capture the error, retry and verify the invoice returns once |

The plan also covers what could go wrong and what must keep working. Here the old archive screen remains a way to recover an invoice. The assistant includes it in the checks so the shortcut does not break the existing route.

### 4. Divide the work without overwriting changes

The coordinator keeps a list of tasks, owners, files, progress and results. If the tool allows several assistants, one can inspect the restore behavior while another prepares unrelated tests. Only one person or assistant edits the same files at a time. If both tasks need the invoice list, they run in order.

When the tool allows model selection, the coordinator matches each task to an available model and its tools. For example, the person or assistant checking the interface needs access to a browser. Each helper receives the relevant decisions, allowed files and expected checks. The coordinator combines the work and checks the whole result. It alone posts to GitHub. When the host offers only one model, the assistant performs the roles in sequence and identifies a self-review.

If a helper goes quiet, the coordinator checks whether it is still editing before assigning its files again. It can retry a temporary interruption once after the first attempt stops. A failed test, conflicting edit or missing permission needs investigation. Changing assistants does not reset the retry count.

### 5. Build the change and try it in the real product

For a bug, the assistant first tries to reproduce it. When practical, it writes a test that fails for the expected reason, makes the smallest relevant change and runs that test again. It checks nearby behavior, runs the project’s standard checks and tries the combined result in the intended environment.

- **Web app** — Try the main action, keyboard controls, narrow screens, refresh and error recovery in a browser.
- **Mobile app** — Try the flow on the intended device, emulator or simulator. Check navigation, retries and what happens when you return to the screen.
- **Import, service or command** — Use controlled inputs, examine the response and check the lasting effect. An import that says “failed” might still have saved unwanted rows.

In the invoice example, a screen that says “Invoice restored” is only part of the check. The assistant needs to reload the real list and find the same invoice exactly once. It records the tested version, steps, expected result, actual result and a screenshot or short log. If it cannot open the app, that check stays **unverified**.

### 6. Review the whole change and fix problems

When available, a separate reviewer examines the work. The reviewer compares the combined changes with the approved preview and plan. The review covers incorrect behavior, lost data, permissions, privacy, accessibility, effects on existing features and how easy the code will be to maintain. It also checks whether the tests would catch the original problem.

Suppose the error message disappears after a failed restore. A reviewer explains how to reproduce it and why the user is stuck. The assistant fixes the message, adds a test for Retry where possible and checks Undo and Dismiss again. It reviews the revised code before drafting the PR.

A significant unresolved defect stops the draft. A missing external check can be disclosed in a draft when it is safe to share, but required evidence must be available before moving forward. An assistant’s review cannot replace a required human approval.

### 7. Give reviewers one clear pull request

The coordinator prepares a [draft like this one](examples/pull-request.md). It opens with what changes for people and why, then explains the implementation, how to try it, risks and how to undo the change. It links the issue and labels each piece of evidence so a reviewer can tell what it proves.

| Evidence | What a reviewer can conclude |
| --- | --- |
| Approved HTML preview | The owner agreed on these interactions and outcomes |
| Screenshot from the actual app | This state was visible in the tested version |
| Reload and retry test results | The recorded steps produced the reported result in the named environment |
| Automated check on GitHub | That particular check ran on the identified version and returned the stated result |

The assistant checks that links work for reviewers and removes private details from anything it shares. It looks for an existing PR for the same work before creating one, preserves human edits and updates the evidence after fixes. If the remote branch changed unexpectedly, it compares the changes before publishing. With local-only instructions or missing write access, you get the proposed title and body locally.

**Our example ends at a draft** because that is what the request asked for. You can inspect the work before deciding whether it should go further.

### 8. Check whether the change can merge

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

### What you get at the end

The final report covers the request, decisions, plan, changes, checks, review findings, fixes, evidence and remaining work. It includes the actual issue and PR links when available, any progress update still waiting to be posted and the confirmed merge result when applicable. It identifies who needs to do what next.

For example, if the session ended after testing only the invoice preview, a useful report would say the following.

> **Preview tested. Product verification pending.** Undo, Dismiss and Retry worked in the simulated list. The [failed restore capture](examples/proof/retry.png) shows the recovery option. We still need to run the real app and verify that restoring the invoice survives a reload. No PR has been opened. The next step is to start the app with test data.

### Running out of context?

You can ask for a handoff at any point, including before a usage limit.

```text
Prepare a handoff to Codex now. Give me one prompt to paste, the exact stopping point, the remaining plan and a checklist of files to carry over.
```

The coordinator keeps a private progress record and refreshes it after meaningful steps. When it sees a limit warning or expects the next step will not fit, it pauses and prepares a continuation before starting more work. A provider may hide its limits or cut off the session suddenly. In that case, use the last saved checkpoint.

1. **Get the handoff.** The assistant returns a message to paste and, when possible, saves it in `CONTINUE.md`. It includes the goal, approved preview, decisions, plan, last verified result, unfinished edits, active helpers, issue and PR status, pending actions and the first safe step.
2. **Bring the right files.** If both assistants can see the same working folder, the prompt may be enough. On another machine or in ChatGPT, attach the reviewed files the next assistant needs, including new files and edits you haven’t committed. A path alone cannot transfer a file. You choose what to share.
3. **Resume carefully.** The receiving assistant checks the actual files, permissions, approvals and GitHub status. If creating a draft timed out, it first looks for that draft. It preserves newer edits, reuses the same issue and resumes the first unfinished step it can safely complete.

See [filled-in handoffs from Claude Code to Codex and ChatGPT](examples/continuation.md). The switch is manual. Software Factory does not send your project to another provider.

## How the skills work together

| Skill | What it returns |
| --- | --- |
| [software-factory](skills/software-factory/SKILL.md) | One tracking issue, progress comments, evidence, checkpoints and a final report |
| [factory-design](skills/factory-design/SKILL.md) | Issue context, focused questions, acceptance criteria, clickable HTML and an explicit decision |
| [factory-plan](skills/factory-plan/SKILL.md) | Steps tied to dependencies, risks, ownership and proof |
| [factory-swarm](skills/factory-swarm/SKILL.md) | Isolated assignments or the same work in sequence, with one bounded retry |
| [factory-build](skills/factory-build/SKILL.md) | Tested changes, screenshots or logs and comparison with the approved preview |
| [factory-review](skills/factory-review/SKILL.md) | Findings, fixes and retest results for the integrated revision |
| [factory-pr](skills/factory-pr/SKILL.md) | One readable draft linked back to its tracking issue when available |
| [factory-merge](skills/factory-merge/SKILL.md) | A verified decision to wait, correct, queue or merge the reviewed commit |

Each role passes its results to the coordinator. You can also call a supporting skill directly. For example, asking `factory-pr` for a draft still requires the approved design, the reviewed changes and the evidence gathered so far. The single ZIP and Markdown guide include the same role instructions in one place.

## See an example

- [Undo an invoice archive](examples/issue-run.md) follows a fictional issue through design and verification. Compare the [archived](examples/proof/archived.png), [restored](examples/proof/restored.png) and [failed](examples/proof/retry.png) states of the preview.
- [Reject an incomplete customer import](examples/text-run.md) starts with a plain request and shows progress comments with evidence, including a blocked test.
- [Sample PR](examples/pull-request.md) shows how to distinguish what reviewers can try now from what still needs testing.

Download [invoice.html](examples/invoice.html) or [job.html](examples/job.html) and open it locally. Neither example uses a server or uploads data.

## Uninstall Software Factory

Choose the tool and scope you originally installed. Jump to [Antigravity](#uninstall-from-antigravity), [Codex](#uninstall-from-codex), [Claude Code](#uninstall-from-claude-code) or [ChatGPT and other assistants](#remove-from-chatgpt-or-another-assistant).

Run **Global** from any folder or **Project** from the project root. Paste one line into a macOS or Linux terminal with `curl` and Python 3. Each command takes effect immediately.

The [installer](https://github.com/madz/software-factory/blob/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py) backs up the eight Software Factory folders, including local edits, under `~/.local/state/software-factory/`. It prints the backup path and removes only those folders from the selected skills directory. Unrelated skills and installations in other directories stay in place. Running the command again on an empty installation does nothing.

**Antigravity and Codex share `.agents/skills/`.** Removing that copy affects both tools in the selected scope. Run either command once. The separate Gemini folder has its own command.

### Uninstall from Antigravity

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --global --uninstall
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --uninstall
```

<details>
<summary>Antigravity only · Uninstall the global copy from ~/.gemini/config/skills/</summary>

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --gemini --uninstall
```

</details>

### Uninstall from Codex

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex --global --uninstall
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex --uninstall
```

### Uninstall from Claude Code

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code --global --uninstall
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code --uninstall
```

### Remove from ChatGPT or another assistant

The ZIP and Markdown commands only download files. A terminal command cannot remove an uploaded skill or edit instructions saved inside another app.

- **ChatGPT** — Open [Plugins → Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), find Software Factory under **Installed** and use its removal option if available. Ask the owner about a managed installation. Deleting a shared skill can affect everyone in the workspace.
- **Other assistants** — Remove the guide from the account or project instructions where you saved it. If you only pasted it into a chat, start a fresh chat. You can keep or discard your downloaded file separately.

### Verify or reverse removal

Open a new session. If the skill still appears, check for another project, user or managed installation. To restore your edits, copy the eight folders from the printed backup into the original skills directory after checking for newer work. To start clean, rerun the [install command](#install-or-update-software-factory).

For a manual uninstall, move only the [eight Software Factory folders](#how-the-skills-work-together) outside the selected skills directory. If the command detects an incomplete pack, a symbolic link or an unfamiliar skill, inspect the folders first and keep anything you cannot identify.

## Verify or adapt

The core requires only the instructions. The [optional read-only checks](docs/checks.md) use Python 3.11+ to find inconsistent snapshots. They never run GitHub writes. From a source checkout, reproduce the tests and release files with these commands.

```sh
python3 -m unittest discover -s tests -v
python3 tools/check.py check-run examples/snapshot.json
python3 tools/check.py check-merge examples/snapshot.json
python3 tools/package.py
```

Edit the canonical skills and regenerate the editions. See [contribution guidance](CONTRIBUTING.md), [manual scenarios](tests/scenarios.md) and [release evidence](docs/verification.md).

## Credits and license

Original work is [MIT licensed](LICENSE). The [source ledger](SOURCES.md) links to original files, licensing and adaptations from [Pstack](https://github.com/painhardcore/pstack), [Gstack](https://github.com/garrytan/gstack), [Matt Pocock](https://github.com/mattpocock/skills), [Superpowers](https://github.com/obra/superpowers) and [Antigravity](https://antigravity.google/docs/swarm/), plus browser testing and CI practices from Anthropic and OpenAI. Keep the [notices](NOTICE.md) with copies. These projects are references, with no required upstream installations.
