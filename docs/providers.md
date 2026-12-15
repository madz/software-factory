# Install and switch providers

The core follows the [Agent Skills format](https://agentskills.io/specification). Use available tools and allowed models. Check workspace policies first. Each assistant may have a different set of tools even on the same account.

## Install one edition

From the target project root on macOS or Linux, paste this block for Antigravity or Codex. For Claude Code, change the destination line to `dest=.claude/skills`. It downloads the pinned public release, checks all three assets against their published hashes and stops on an existing name before copying. The checksum verifies the download against the release manifest. Review the contents before enabling skills.

```sh
(
  set -eu
  dest=.agents/skills
  stage=$(mktemp -d)
  gh release download v1.0.0 --repo madz/software-factory --dir "$stage" --pattern 'software-factory*' --pattern SHA256SUMS
  (cd "$stage" && shasum -a 256 -c SHA256SUMS)
  unzip -q "$stage/software-factory-pack.zip" -d "$stage/pack"
  for src in "$stage"/pack/*; do
    name=$(basename "$src")
    if [ -e "$dest/$name" ] || [ -L "$dest/$name" ]; then
      echo "Already exists: $dest/$name"
      exit 1
    fi
  done
  mkdir -p "$dest"
  cp -R "$stage/pack/." "$dest/"
  echo "Installed in $dest. Download directory $stage"
)
```

Without GitHub CLI, use the [release page](https://github.com/madz/software-factory/releases/tag/v1.0.0). On Windows or any desktop, extract into a temporary folder, inspect the files and copy the eight folders into the destination above. Each skill must sit directly under the skills directory. Open a fresh session and confirm the coordinator is discoverable. The single skill is an alternative for hosts that accept only one folder.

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

Keep one edition per scope. For an update extract the new version separately and compare it with the installed folders. Preserve local edits, then move only the eight prior folders listed in the [role map](../README.md) to a backup outside discovery paths. Repeat the installation with the new tag. To uninstall, leave those folders outside the discovery path and refresh the session. For an uploaded skill use the host's skill manager. A pasted guide has no persistent installation.
