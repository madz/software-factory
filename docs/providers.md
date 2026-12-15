# Install and switch providers

The core follows the [Agent Skills format](https://agentskills.io/specification). Use available tools and allowed models. Check workspace policies first. Each assistant may have a different set of tools even on the same account.

## Install one edition

Follow [Install or update Software Factory](../README.md#install-or-update-software-factory) for the project folders, terminal command, ChatGPT upload and copy-and-paste options. Choose one edition per host to avoid duplicate skill names.

## Invoke

| Host | Example and capability notes |
| --- | --- |
| [Antigravity](https://antigravity.google/docs/skills/) | “Use software-factory on #42, draft only.” Use the [shared swarm](https://antigravity.google/docs/swarm/) for ready assignments when available and authorized. Otherwise serialize. |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/software-factory local only, improve search empty states`. Use available [subagents](https://code.claude.com/docs/en/sub-agents) with separate writable scopes. |
| [Codex](https://developers.openai.com/codex/skills/) | `$software-factory on #42, draft only`. Use permitted [subagents](https://developers.openai.com/codex/subagents/) or one assistant. |
| [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | Where enabled, choose Plugins → Skills → Add → Upload and use `software-factory.zip`. If unavailable, attach or paste `software-factory.md` followed by a request. Confirm repository and browser access before claiming a result. |
| Other tools | Load the pasted guide or the single folder. Map the roles to the host's tool and model controls. State limitations before using sequential execution. |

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

## Update or remove

Copy the [command for your provider and scope](../README.md#install-or-update-software-factory) again to get the latest release. Run **Global** from any folder or **Project** from the same project root. If Antigravity uses `~/.gemini/config/skills/`, choose the command for that folder. Keep one edition per scope.

Choose your [uninstall command](../README.md#uninstall-software-factory) for the same tool and scope. The command saves a backup before removing the pack. Antigravity and Codex share the same `.agents/skills/` installation. For ChatGPT and saved instructions, follow the [in-app removal steps](../README.md#remove-from-chatgpt-or-another-assistant).
