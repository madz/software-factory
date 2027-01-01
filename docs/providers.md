# Install and switch providers

The core follows the [Agent Skills format](https://agentskills.io/specification). Use available tools and allowed models. Check workspace policies first. Each assistant may have a different set of tools even on the same account.

## Install one edition

Follow [Install or update Software Factory](../README.md#install-or-update-software-factory) for the project folders, terminal command, ChatGPT upload and copy-and-paste options. Choose one edition per host to avoid duplicate skill names.

## Manual installation

For Windows or a setup without scripts, choose one download.

- **Antigravity, Codex or Claude Code** — [Unzip the pack](https://github.com/madz/software-factory/releases/latest/download/software-factory-pack.zip). Back up any previous Software Factory folders outside the skills directory. Copy all eleven folders directly into `.agents/skills/` or, for Claude Code, `.claude/skills/`. Create the destination if needed and leave unrelated skills in place.
- **ChatGPT** — [Download the ZIP](https://github.com/madz/software-factory/releases/latest/download/software-factory.zip) and follow the [upload step](../README.md#chatgpt).
- **Other assistants** — [Download the Markdown guide](https://github.com/madz/software-factory/releases/latest/download/software-factory.md) and attach or paste it.

## Invoke

| Host | Example and capability notes |
| --- | --- |
| [Antigravity](https://antigravity.google/docs/skills/) | “Use software-factory on #42, draft only.” Use the [shared swarm](https://antigravity.google/docs/swarm/) for ready assignments when available and authorized. Otherwise serialize. |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/software-factory local only, improve search empty states`. Use available [subagents](https://code.claude.com/docs/en/sub-agents) with separate writable scopes. |
| [Codex](https://developers.openai.com/codex/skills/) | `$software-factory on #42, draft only`. Use permitted [subagents](https://developers.openai.com/codex/subagents/) or one assistant. |
| [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | Where enabled, choose Plugins → Skills → Add → Upload and use `software-factory.zip`. If unavailable, attach or paste `software-factory.md` followed by a request. Confirm repository and browser access before claiming a result. |
| Other tools | Load the pasted guide or the single folder. Map the roles to the host's tool and model controls. State limitations before using sequential execution. |

## Choose models

Every new run starts by detecting the agents and models on your machine and listing them by version, newest first. You then pick a model and an effort level for planning, implementation, and verification and review. Hosts with an interactive question tool show choices to pick from. Others ask in chat with a numbered list. Name the models and effort in the request to skip the questions.

```text
Use Software Factory on #42, draft only. Plan with Opus on high effort,
implement with Codex on its default model and effort, and verify and review
with Opus on high effort.
```

Detection never installs anything or signs in. An agent must already be installed and signed in to be offered. Chat-only hosts can offer only the models they expose. The assistant you started keeps coordinating on its own model. See the [model selection procedure](../skills/software-factory/references/model-selection.md) for the commands it uses.

## Optional stop-hook & target-repo contracts

- **Completion gate stop hook**: If your host supports turn-end hooks (such as Claude Code `Stop` hooks or a shell loop wrapper), run `check-loop` with the installed `software-factory/scripts/check.py` (or `python3 tools/check.py check-loop .factory/run.json` in a checkout). Treat exit `0` as done, exit `1` as continue with the reported missing items, and exit `3` as an explicit stall/blocker halt. See [optional checks](checks.md#wiring-check-loop-as-a-deterministic-stop-hook).
- **Target-repo verification contract (`factory.json`)**: Target repositories may optionally commit a small `factory.json` declaring local backend/emulator start commands, readiness URLs, production-guard env vars, app boot command, reset/seed scripts and teardown command so `factory-verify` runs deterministically without guesswork. When absent, `factory-verify` discovers commands from standard project files (`firebase.json`, `package.json`, `docker-compose.yml`, etc.).

## Handoff and recovery

The human may see context or quota indicators that an assistant cannot read. They are distinct budgets. Check [Claude Code commands](https://code.claude.com/docs/en/commands), [Codex CLI status](https://developers.openai.com/codex/cli/slash-commands/) or [Antigravity commands](https://antigravity.google/docs/cheatsheet/) where applicable. A user-visible meter alone does not guarantee an automatic warning to the model.

```text
Handoff to ChatGPT now. The next session cannot see this checkout.
Give me the filled-in continuation prompt and only the safe files it needs.
```

```text
Resume the attached CONTINUE.md in this workspace. Check the real state and permissions first, then continue the earliest safe unfinished step.
```

See the [handoff procedure](../skills/software-factory/references/continuation.md) for same-machine edits, missing files and emergency recovery. If the previous session ended abruptly, supply its most recent checkpoint and any newer local changes. Do not send restricted data to another provider.

## Backups and removal

The install and update commands run a [pinned installer](https://github.com/madz/software-factory/blob/b026a0d2a76515e0a2257e72f0896c1d09a23e88/tools/install.py) that verifies the SHA-256 checksum published with the [latest release](https://github.com/madz/software-factory/releases/latest). The version of the skill pack updates independently of the installer.

The installer checks all eleven skill folders (and recognizes earlier eight-, nine- and ten-skill installations so upgrades back up your existing folders and install all eleven). It skips an identical pack and stops on a partial installation or linked skill folders. Before replacing a pack, it saves the previous folders under `~/.local/state/software-factory/` and prints the backup path. Other skills stay in place. Reapply local edits from the backup as needed.

Copy the [command for your provider and scope](../README.md#install-or-update-software-factory) again to get the latest release. Run **Global** from any folder or **Project** from the same project root. If Antigravity uses `~/.gemini/config/skills/`, choose the command for that folder. Keep one edition per scope.

Choose your [uninstall command](../README.md#uninstall-software-factory) for the same tool and scope. The command saves a backup before removing the pack. Antigravity and Codex share the same `.agents/skills/` installation. For ChatGPT and saved instructions, follow the [in-app removal steps](#remove-from-chatgpt-or-another-assistant).

### Remove from ChatGPT or another assistant

The ZIP and Markdown commands only download files. A terminal command cannot remove an uploaded skill or edit instructions saved inside another app.

- **ChatGPT** — Open [Plugins → Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), find Software Factory under **Installed** and use its removal option if available. Ask the owner about a managed installation. Deleting a shared skill can affect everyone in the workspace.
- **Other assistants** — Remove the guide from the account or project instructions where you saved it. If you only pasted it into a chat, start a fresh chat. You can keep or discard your downloaded file separately.

### Verify or reverse removal

Open a new session. If the skill still appears, check for another project, user or managed installation. To restore your edits, copy the folders from the printed backup into the original skills directory after checking for newer work. To start clean, rerun the [install command](../README.md#install-or-update-software-factory).

For a manual uninstall, move only the [eleven Software Factory folders](workflow.md#how-the-skills-work-together) outside the selected skills directory. If the command detects an incomplete pack, a symbolic link or an unfamiliar skill, inspect the folders first and keep anything you cannot identify.
