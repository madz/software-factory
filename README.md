# Software Factory

Give your coding assistant a task or GitHub issue. It shows you a clickable preview, builds and tests the change after you approve it, then prepares a pull request (PR) with evidence.

[Install or update](#install-or-update-software-factory) · [Try it](#start-in-one-minute) · [Flowchart](#how-software-factory-works) · [Switch assistants](#running-out-of-context) · [Uninstall](#uninstall-software-factory)

<a name="how-to-install-software-factory"></a>
<a name="how-to-update-software-factory"></a>

## Install or update Software Factory

Expand your tool and copy one command. **Run it again to update.** Use a macOS or Linux terminal with `curl` and Python 3, or [install manually](docs/providers.md#manual-installation).

- **Global** works across projects. Run it from any folder.
- **Project** works in one repository. Run it from the project root.

Antigravity and Codex share `.agents/skills/`. Install once if you use both. The [installer](https://github.com/madz/software-factory/blob/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py) backs up local edits before updating.

<a name="antigravity"></a>
<details>
<summary><strong>Antigravity</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity
```

**Gemini folder only** · `~/.gemini/config/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --gemini
```

</details>

<a name="codex"></a>
<details>
<summary><strong>Codex</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex
```

</details>

<a name="claude-code"></a>
<details>
<summary><strong>Claude Code</strong></summary>

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code --global
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code
```

</details>

<a name="chatgpt"></a>
<details>
<summary><strong>ChatGPT</strong></summary>

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - chatgpt
```

Leave the [downloaded ZIP](https://github.com/madz/software-factory/releases/latest/download/software-factory.zip) unopened. In [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), choose **Plugins → Skills → Add → Upload** and select the file. Keep one active copy.

</details>

<a name="other-assistants"></a>
<details>
<summary><strong>Other assistants</strong></summary>

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - markdown
```

Attach the [Markdown guide](https://github.com/madz/software-factory/releases/latest/download/software-factory.md) to a chat or paste it into your assistant’s instructions. Replace it when you update.

</details>

## Start in one minute

Open a new session in your project. Try a task without publishing anything.

```text
Use Software Factory, local only. Let people undo an accidental invoice archive.
```

Or use a GitHub issue number or link.

```text
Use Software Factory on #42 in this repository. Stop at a draft PR.
```

<a name="choose-where-to-stop"></a>

| Say | Where the assistant stops |
| --- | --- |
| `local only` | Keeps all work local |
| `draft only` | Opens or updates a draft PR |
| `ready only` | Marks the PR ready for review |
| `full run` | Merges only when authorized and all required checks and reviews pass |

## How Software Factory works

<a name="how-issue-tracking-works"></a>

The assistant reads your issue and its comments or, with permission, creates one for your task. It posts progress and evidence there. Say `no issue tracking` to skip issue creation and updates.

```mermaid
flowchart TD
    accTitle: From request to confirmed merge
    accDescr: Approve the preview, build, test, review and check the PR. Fix failures before merging. Pause at any step to switch providers.
    A(["Task or issue"]) --> B["Clarify the goal<br/>Try the preview"]
    B --> C{"You approve?"}
    C -->|Revise| B
    C -->|Yes| D["Plan and assign"]
    D --> E["Build and test"]
    E -->|Retry once| D
    E --> F["Review the code"]
    F -->|Verified| G["Draft PR with<br/>evidence"]
    G --> H{"Checks and<br/>approvals?"}
    H -->|Fix| E
    H -->|Yes, if authorized| I["Merge or queue<br/>Confirm merge"]
    I --> J(["Done"])
    classDef bookend fill:#115e59,stroke:#115e59,color:#fff
    classDef decision fill:#fff3ce,stroke:#bd7d12,color:#523400
    classDef action fill:#edf6fb,stroke:#41738a,color:#18334e
    class A,J bookend
    class C,H decision
    class B,D,E,F,G,I action
```

If a task is interrupted, confirm the worker stopped before retrying once. If it stalls again, pause and report. Failed checks need a fix and a retest. Merging waits for all required approvals.

<a name="how-the-skills-work-together"></a>
<a name="see-an-example"></a>

[Walk through an example](docs/workflow.md) · [Meet the eight skills](docs/workflow.md#how-the-skills-work-together) · [See a sample PR](examples/pull-request.md)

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

For example, move from Claude Code to Codex or ChatGPT. Share only the files needed. The retry count stays the same. [See handoff examples](examples/continuation.md).

## Uninstall Software Factory

Choose the same tool and scope you installed. **Removal is immediate.** The installer first saves your eight skill folders under `~/.local/state/software-factory/`. Removing a shared copy affects both Antigravity and Codex.

<a name="uninstall-from-antigravity"></a>
<details>
<summary><strong>Uninstall from Antigravity</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --global --uninstall
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --uninstall
```

**Gemini folder only** · `~/.gemini/config/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - antigravity --gemini --uninstall
```

</details>

<a name="uninstall-from-codex"></a>
<details>
<summary><strong>Uninstall from Codex</strong></summary>

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex --global --uninstall
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - codex --uninstall
```

</details>

<a name="uninstall-from-claude-code"></a>
<details>
<summary><strong>Uninstall from Claude Code</strong></summary>

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code --global --uninstall
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/803c3dae243f48447961f719d1b6d12c1d25d1b4/tools/install.py | python3 -I - claude-code --uninstall
```

</details>

<a name="remove-from-chatgpt-or-another-assistant"></a>

For **ChatGPT**, use **Plugins → Skills** or ask your workspace admin. For other assistants, remove the saved instructions. [Backups and manual removal](docs/providers.md#backups-and-removal)

<a name="verify-or-adapt"></a>

## Credits and license

Released under the [MIT license](LICENSE). See [sources and credits](SOURCES.md) for Pstack, Gstack, Matt Pocock, Superpowers and Antigravity. Keep the [notices](NOTICE.md) with copies.

[Contribute](CONTRIBUTING.md) · [Provider setup](docs/providers.md) · [Optional checks](docs/checks.md) · [Verification](docs/verification.md)
