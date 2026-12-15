# Software Factory

Turn a task or a GitHub issue into a reviewed pull request. Approve the behavior in a clickable HTML preview, verify the real change, and carry unfinished work to another assistant without starting over.

<a name="how-to-install-software-factory"></a>
<a name="how-to-update-software-factory"></a>

## Install or update Software Factory

**Run the same command to install or update.** Pick your tool and paste one line into a macOS or Linux terminal with `curl` and Python 3. No GitHub login is needed. You can also [install manually](#manual-installation).

Choose **Global** to use the skills across all your projects, or **Project** for one repository. Run a global command from any folder and a project command from the project root.

Antigravity and Codex share the same skills directory. If you use both, run one command for your chosen scope.

### Antigravity

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - antigravity --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - antigravity
```

<details>
<summary>Antigravity only · Global installation in ~/.gemini/config/skills/</summary>

If your installation uses this folder, run this command for both installs and updates.

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - antigravity --gemini
```

</details>

### Codex

**Global** · `~/.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - codex --global
```

**Project** · `.agents/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - codex
```

### Claude Code

**Global** · `~/.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - claude-code --global
```

**Project** · `.claude/skills/`

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - claude-code
```

After installing the pack in any of these tools, start a new session and try `Use Software Factory, local only. Add an Undo action.`

### ChatGPT

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - chatgpt
```

ChatGPT uses a workspace upload. The command prints the path to the new ZIP. Keep it zipped and upload it in [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) under **Plugins → Skills → Add → Upload**. Save any customizations first and keep one active copy. For a managed skill, ask its owner to update it.

### Other assistants

```sh
curl -qfsSL https://raw.githubusercontent.com/madz/software-factory/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py | python3 -I - markdown
```

For reuse across chats, save the Markdown guide in your assistant’s instructions if supported. Otherwise, attach it in a fresh chat. Both download commands save a new copy under `~/Downloads/`.

<details>
<summary>How updates and backups work</summary>

Each command runs a [pinned installer](https://github.com/madz/software-factory/blob/7f869a0b8a93914a1d51aa9f1af0cfee768e032d/tools/install.py) that verifies the SHA-256 checksum published with the [latest release](https://github.com/madz/software-factory/releases/latest). The version of the skill pack updates independently of the installer.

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

Replace the sample issue or append your task. An explicit full run can publish and merge within the authority you grant. Use **local only**, **draft only** or **ready only** to set a smaller boundary. Approving a mockup alone grants no GitHub rights. Repository protections and host permissions still apply.

## How issue tracking works

**Start with a description.** Software Factory creates one GitHub issue in the confirmed project before implementation. It returns the link and records the goal, acceptance criteria, proposed steps and verification plan. If you supply an issue number or URL, it reads the issue and comments and uses that same thread.

**Follow progress.** The coordinator posts concise updates when the plan is approved, work is verified, a blocker changes, a PR opens or the run finishes. Each update explains what changed, links to available evidence such as screenshots, tests or CI, and states what happens next. The issue URL and pending updates follow you across model handoffs.

**Control what gets posted.** Use `local only` for zero remote writes, or `no issue tracking` to skip issue creation and comments while allowing other authorized work. If GitHub Issues is disabled or inaccessible, the assistant explains the gap and prepares a local draft. Only shareable evidence goes in GitHub.

[Example issue and progress comments](examples/text-run.md) · [Full tracking procedure](skills/software-factory/references/issue-tracking.md)

## Running out of context?

```text
Prepare a handoff to Codex now. Give me one prompt to paste, the exact stopping point, the remaining plan and a checklist of files to carry over.
```

The coordinator also does this when it sees a limit warning with work left. It saves a private `CONTINUE.md` when possible or returns the text in chat. With a shared checkout, paste it in the next assistant. For another computer or ChatGPT, attach the listed, reviewed files, including any changes that exist only locally. The receiver first verifies the workspace, permissions and uncertain writes.

A provider may hide usage or end the session without warning. Use the latest rolling checkpoint in that case. No automatic provider switch or background file transfer occurs. See the [Claude Code to Codex and ChatGPT examples](examples/continuation.md).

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

Use a supporting skill directly for one step. Its prerequisites still apply. Required checks that are missing, skipped, stale or unsuccessful block the merge. A new head triggers renewed verification. A queued PR stays queued until GitHub confirms the outcome.

## See an example

[Issue walkthrough](examples/issue-run.md) · [Plain-language job](examples/text-run.md) · [Sample PR](examples/pull-request.md)

![A failed restore keeps the invoice archived and offers Retry in the simulated preview](examples/proof/retry.png)

The image shows the simulated error state. To interact, download [invoice.html](examples/invoice.html) or [job.html](examples/job.html) and open it locally. Neither uses a server or uploads data.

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
