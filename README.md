# Software Factory

Describe what you want to change or share a GitHub issue. Your coding assistant lets you pick the AI models and effort levels to use, grills the idea with sharp questions and improvement suggestions until you're satisfied, shows you a product-matched clickable preview, explains the plan in plain terms, loops until every planned item is built and verified live in a real localhost browser or phone emulator, exports a visual HTML proof report to chat and your GitHub issue, audits the diff, and prepares a **pull request (PR)**.

[Install or update](#install-or-update-software-factory) · [Try it](#start-in-one-minute) · [Choose models](#choose-your-models) · [Meet the skills](#how-the-skills-work-together) · [Flowchart](#how-software-factory-works) · [Switch assistants](#running-out-of-context) · [Uninstall](#uninstall-software-factory)

<a name="how-to-install-software-factory"></a>
<a name="how-to-update-software-factory"></a>

## Install or update Software Factory

Choose your tool below. You can [download the files without using a terminal](docs/providers.md#manual-installation) or copy one command into a macOS or Linux terminal with `curl` and Python 3. **Run the same command to update.**

- **Global** works across projects. Run it from any folder.
- **Project** limits the installation to one project. Run it from that project’s main folder.

Antigravity and Codex share `.agents/skills/`. Install once if you use both. The [installer](https://github.com/madz/software-factory/blob/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py) backs up local edits before updating and upgrades existing 8-, 9- and 10-skill installs cleanly to the 11-skill pack with its progress board.

<a name="antigravity"></a>
<details>
<summary><strong>Antigravity</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - antigravity --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - antigravity
```

**Gemini folder only** · `~/.gemini/config/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - antigravity --gemini
```

</details>

<a name="codex"></a>
<details>
<summary><strong>Codex</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - codex --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - codex
```

</details>

<a name="claude-code"></a>
<details>
<summary><strong>Claude Code</strong></summary>

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - claude-code --global
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - claude-code
```

</details>

<a name="chatgpt"></a>
<details>
<summary><strong>ChatGPT</strong></summary>

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - chatgpt
```

Leave the [downloaded ZIP](https://github.com/madz/software-factory/releases/latest/download/software-factory.zip) unopened. In [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), choose **Plugins → Skills → Add → Upload** and select the file. Keep one active copy.

</details>

<a name="other-assistants"></a>
<details>
<summary><strong>Other assistants</strong></summary>

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - markdown
```

Attach the [Markdown guide](https://github.com/madz/software-factory/releases/latest/download/software-factory.md) to a chat or paste it into your assistant’s instructions. Replace it when you update.

</details>

## Start in one minute

Open a new session in your project. Try a task without publishing anything.

```text
Use Software Factory, local only. Let people undo an accidental invoice archive.
```

First you [pick the models and effort](#choose-your-models). Reply `defaults` to accept the suggestions and start.

If the task is already tracked on GitHub, replace `#42` with its issue number or link.

```text
Use Software Factory on #42 in this repository. Stop at a draft PR.
```

<a name="choose-where-to-stop"></a>

A **draft** is a first version of the PR. **Merging** adds the reviewed changes to the project. You choose how far the assistant goes.

| Say | What the assistant does |
| --- | --- |
| `local only` | Works in your project without posting to GitHub |
| `draft only` | Opens or updates a draft PR |
| `ready only` | Marks the PR ready for review |
| `full run` | Merges only when authorized and all required checks and reviews pass |

## Choose your models

Before a new run does anything else, it checks which AI agents and models work on your machine. It does not open your project until you answer.

1. **See your models.** They are listed with their versions, newest first for each agent.
2. **Pick a model** for planning, implementation, and verification and review.
3. **Pick an effort level** for each one. You only see the levels that model supports. Higher effort usually means deeper thinking, more time and more of your allowance.

The list looks like this. The names are made up, and bold marks a model's default effort.

| # | Agent | Model | Version | Effort levels |
| --- | --- | --- | --- | --- |
| 1 | This app | Model A | 3.2 | low, **medium**, high, max |
| 2 | This app | Model A | 3.1 | low, **medium**, high |
| 3 | Another agent | Model B | not reported | none offered |

In apps with built-in questions, such as Claude Code, you pick from a few choices. To use any other model on the list, type its number. Elsewhere you answer in chat, such as `plan 1 high, build 2 medium, review 1 high`.

Here is one way to split the work.

| Work | What it covers | Example model | Example effort |
| --- | --- | --- | --- |
| **Planning** | Questions, preview and plan | Claude Code with Opus | High |
| **Implementation** | Building and fixes | Codex on its default model | Medium |
| **Verification and review** | Live checks, proof and code review | Claude Code with Opus | High |

Reply `defaults` to accept the suggestions. To skip the questions, name the models and effort in your request. If you leave out the effort, you are asked for it.

```text
Use Software Factory on #42, draft only. Plan with Opus on high effort,
implement with Codex on its default model and effort, and verify and review
with Opus on high effort.
```

- **Agents must be ready to use.** Only agents already installed and responding are offered. The assistant never installs anything or signs in for you. With one model available, it only asks about effort.
- **Other providers see your files.** Choosing another provider's agent sends it the relevant project files and uses that account's allowance. Your choice covers that run only.
- **Your choices stick.** They carry through resumes and handoffs. If a model stops working, the assistant asks for a replacement and never switches silently.
- **The assistant you started keeps coordinating** on its own model. Switch models in that app to change it.

[See how detection works](skills/software-factory/references/model-selection.md)

## How the skills work together

A **skill** is a set of instructions your assistant follows for a specific job. Start with `software-factory`. It coordinates the other ten skills in a strict completion loop, even when one assistant does all the work. Select a skill name to read its instructions.

| Skill | What it does for you |
| --- | --- |
| [software-factory](skills/software-factory/SKILL.md) | **Coordinates the work.** Asks which models and effort levels to use, locks the plan, enforces the completion loop, posts progress when allowed and saves where to resume. |
| [factory-grill](skills/factory-grill/SKILL.md) | **Grills the idea or plan.** Runs codebase-grounded decision rounds (`Q` with defaults + proactive `I` improvement ideas) until you're satisfied, then hands off an Agreed Decision Brief. |
| [factory-design](skills/factory-design/SKILL.md) | **Previews the change.** Inspects your app's real look and layout, freezes criteria and makes a product-matched clickable HTML preview for you to approve. |
| [factory-plan](skills/factory-plan/SKILL.md) | **Plans in plain English + steps.** Opens with a plain-English summary, then breaks the change into dependency-ordered slices, seed needs and testable proof. |
| [factory-swarm](skills/factory-swarm/SKILL.md) | **Divides the work.** Cycles ready waves across assistants with isolated workspaces and exclusive file ownership. |
| [factory-build](skills/factory-build/SKILL.md) | **Builds and unit-tests.** Implements each task with regression, static and build checks without weakening tests. |
| [factory-verify](skills/factory-verify/SKILL.md) | **Verifies live flows.** Runs E2E tests in a real localhost browser or phone emulator/simulator connected to a local Firebase Emulator, local server or authorized staging server—not headless/script-only—seeds test data and tears down cleanly. |
| [factory-proof](skills/factory-proof/SKILL.md) | **Exports visual E2E proof.** Captures final live E2E screenshot(s), redacts sensitive data, exports a self-contained HTML proof report and shares it in chat and on the linked GitHub issue. |
| [factory-review](skills/factory-review/SKILL.md) | **Checks the changes.** Audits behavior, security, spec completeness, proof redaction and anti-gaming, then re-verifies fixes. |
| [factory-pr](skills/factory-pr/SKILL.md) | **Prepares the PR.** Explains what changed, why it matters and how to verify it. Links the issue, E2E evidence and proof report. |
| [factory-merge](skills/factory-merge/SKILL.md) | **Guards the merge.** Checks the completion gate, latest code, required tests and approvals. Merges only with permission. |

**Example** — For the invoice request above, you try **Undo** in the preview first. After you approve it, the assistant explains the plan in plain terms, builds the change, boots the app against a seeded local backend, captures final live screenshot proof into a self-contained [HTML proof report](examples/proof-report.html), and shares it in chat and on the issue. [See an E2E verification example](examples/e2e-verify.md).

## See progress at a glance

The progress board shows the stage a run has reached, which tasks depend on each other, what is blocked and what still needs proof. Select a task to inspect it, write a review note and copy your notes back to the assistant. A timeline shows where the time went, and the board marks what changed since your last review.

![Progress board with stages, a task dependency graph and the details of a task that needs correction.](examples/proof/board.png)

New runs open the board in your default browser and record timeline history. On resume, the assistant reuses the matching tab or opens one if it was closed. A visible, idle board checks for a restart every 10 seconds. Use **Pause refresh** to suspend checks. If the assistant cannot check tabs, it shares the link and keeps recording history. Say “no board” to skip it. Hosts without browser access can share the file. Without the scripts or Python 3.10+, you get a text summary.

To start it manually, use the command below. This example uses a Claude Code project install. For Antigravity and Codex, replace `.claude` with `.agents`.

```sh
python3 .claude/skills/software-factory/scripts/board.py .factory/run.json --live
```

It is one offline HTML file with no server. You can also [print a public summary or list several runs](docs/checks.md#share-a-public-summary). Without Python, ask your assistant for progress and it replies with a text table. [Learn about the board](docs/checks.md#see-the-run-as-a-progress-board) · [Download the example](examples/board.html)

## How Software Factory works

<a name="how-issue-tracking-works"></a>

The assistant reads your issue and its comments or, with permission, creates one for your task. It posts progress and evidence there. Say `no issue tracking` to skip issue creation and updates.

```mermaid
flowchart TD
    accTitle: From request to confirmed merge
    accDescr: Choose models and effort, approve the preview, loop through waves, build, boot live E2E verification, review and check the PR until every planned item passes. Fix failures before merging. Pause at any step to switch providers.
    A(["Task or issue"]) --> M["Choose models and effort"]
    M --> Q["Grill idea & suggest<br/>improvements"]
    Q --> B["Try product-matched<br/>preview"]
    B --> C{"You approve?"}
    C -->|Revise| B
    C -->|Yes| D["Lock plan &<br/>assign next wave"]
    D --> E["Build & unit-test"]
    E -->|Next wave| D
    E --> V["Boot app & local<br/>backend, seed, E2E"]
    V -->|Fix defect| D
    V --> P["Export HTML proof<br/>Share in chat & issue"]
    P --> F["Review & audit<br/>anti-gaming"]
    F -->|Fix defect| D
    F --> K{"All planned items<br/>verified?"}
    K -->|Remaining| D
    K -->|Yes| G["Draft PR with<br/>E2E evidence"]
    G --> H{"Checks and<br/>approvals?"}
    H -->|Fix| D
    H -->|Yes, if authorized| I["Merge or queue<br/>Confirm merge"]
    I --> J(["Done"])
    classDef bookend fill:#115e59,stroke:#115e59,color:#fff
    classDef decision fill:#fff3ce,stroke:#bd7d12,color:#523400
    classDef action fill:#edf6fb,stroke:#41738a,color:#18334e
    class A,J bookend
    class C,K,H decision
    class M,Q,B,D,E,V,P,F,G,I action
```

The coordinator keeps iterating until every planned task and approved criterion passes on the latest integrated revision. Transient interruptions allow one retry (max 2 attempts); repeated identical failures trip a 3-stall circuit breaker so a blocked run escalates or hands off cleanly instead of looping forever. Merging waits for all required approvals.

- **Decision-tree grilling (`factory-grill`)** — Before building a mockup (or anytime you want to stress-test a plan), inspects your repo first, runs quick rounds of frontier questions (`Q` with recommended defaults) plus proactive codebase-grounded improvement ideas (`I` with impact/effort), supports fast-track shortcuts (`"accept all defaults"`, `"skip grill"`), and hands an Agreed Decision Brief straight to `factory-design` so nothing is asked twice.
- **Strict completion loop** — Once approved, planned tasks and criteria are frozen; nothing is quietly dropped or deferred as follow-up. Wire `check.py check-loop .factory/run.json` from the skill's `scripts` folder into host stop hooks for a deterministic exit gate ([details](docs/checks.md#wiring-check-loop-as-a-deterministic-stop-hook)).
- **Live E2E verification (`factory-verify`)** — Runs end-to-end checks interactively in a **real localhost browser or phone emulator/simulator** connected to a local Firebase Emulator, local server or explicitly authorized staging server (rather than relying solely on headless or script-only checks), hard-aborts on production endpoints or live prod credentials, seeds deterministic data, validates real flows plus hard-reload backend persistence and holdout edge cases, and tears down cleanly. Target repos can optionally add a `factory.json` contract ([example](examples/e2e-verify.md)).
- **Visual HTML proof (`factory-proof`)** — Captures final live E2E screenshots (e.g., verifying a button change), redacts secrets/PII, exports a standalone HTML proof report with inline images ([sample report](examples/proof-report.html)), and shares it in chat and on the linked GitHub issue when tracking is enabled.
- **Plain-English plans (`factory-plan`)** — Every plan opens with a concise plain-English summary before the technical dependency table.
- **Anti-gaming review** — `factory-review` checks that no planned items were skipped, no tests were deleted/weakened/hardcoded, no unredacted proof leaked, and no emulator or seed overrides leaked into production paths.

<a name="see-an-example"></a>

[Walk through an example](docs/workflow.md) · [See an E2E verify run](examples/e2e-verify.md) · [See an HTML proof report](examples/proof-report.html) · [See a sample PR](examples/pull-request.md)

## Running out of context?

You can switch providers at any step.

```mermaid
flowchart TD
    accTitle: Switch assistants at any step
    accDescr: Save progress, paste the handoff in another assistant, check current work and resume.
    Pause(["Near a limit?"]) --> Save["Save the plan,<br/>progress and files"]
    Save --> Paste["Paste in a new<br/>assistant and<br/>check progress"]
    Paste --> Resume(["Resume"])
    classDef handoff fill:#eeeaff,stroke:#7863bd,color:#34245b
    class Pause,Save,Paste,Resume handoff
```

```text
Prepare a handoff to Codex with the plan, progress, files I need and the next step.
```

For example, move from Claude Code to Codex or ChatGPT. Share only the files needed. The retry and stall counts stay the same. [See handoff examples](examples/continuation.md).

## Uninstall Software Factory

Choose the same tool and scope you installed. **Removal is immediate.** The installer first saves your installed skill folders (eleven in the latest pack, or eight/nine/ten from earlier releases) under `~/.local/state/software-factory/`. Removing a shared copy affects both Antigravity and Codex.

<a name="uninstall-from-antigravity"></a>
<details>
<summary><strong>Uninstall from Antigravity</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - antigravity --global --uninstall
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - antigravity --uninstall
```

**Gemini folder only** · `~/.gemini/config/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - antigravity --gemini --uninstall
```

</details>

<a name="uninstall-from-codex"></a>
<details>
<summary><strong>Uninstall from Codex</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - codex --global --uninstall
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - codex --uninstall
```

</details>

<a name="uninstall-from-claude-code"></a>
<details>
<summary><strong>Uninstall from Claude Code</strong></summary>

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - claude-code --global --uninstall
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py | python3 -I - claude-code --uninstall
```

</details>

<a name="remove-from-chatgpt-or-another-assistant"></a>

For **ChatGPT**, use **Plugins → Skills** or ask your workspace admin. For other assistants, remove the saved instructions. [Backups and manual removal](docs/providers.md#backups-and-removal)

<a name="verify-or-adapt"></a>

## Credits and license

Released under the [MIT license](LICENSE). See [sources and credits](SOURCES.md) for Pstack, Gstack, Matt Pocock, Superpowers, Antigravity, Anthropic, StrongDM and OpenAI references. Keep the [notices](NOTICE.md) with copies.

[Contribute](CONTRIBUTING.md) · [Provider setup](docs/providers.md) · [Optional checks](docs/checks.md) · [Verification](docs/verification.md)
