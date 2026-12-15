# Software Factory

Turn a task or a GitHub issue into a reviewed pull request. Approve the behavior in a clickable HTML preview, verify the real change, and carry unfinished work to another assistant without starting over.

## How to install Software Factory

Already installed? [Update to the latest release](#how-to-update-software-factory).

Choose one method for your tool. You don’t need Python or an existing GitHub issue to get started.

### Antigravity, Codex or Claude Code

1. [Download the full skill pack](https://github.com/madz/software-factory/releases/download/v1.1.0/software-factory-pack.zip) and unzip it.
2. Open the root of the project where you want to use Software Factory. Create the folder shown below if it doesn’t exist.
3. Copy **all eight skill folders** from the extracted pack directly into that folder. Keep any existing skills. If a name already exists, follow the [update instructions](#how-to-update-software-factory) first.
4. Open a new session in that project and try the matching prompt.

| Tool | Folder inside your project | First prompt |
| --- | --- | --- |
| Antigravity | `.agents/skills/` | `Use Software Factory, local only. Add an Undo action.` |
| Codex | `.agents/skills/` | `$software-factory local only, add an Undo action.` |
| Claude Code | `.claude/skills/` | `/software-factory local only, add an Undo action.` |

**Check the folder layout.** In Codex or Antigravity, the entry file should be `.agents/skills/software-factory/SKILL.md`. In Claude Code, it should be `.claude/skills/software-factory/SKILL.md`. If you see an extra `software-factory-pack` folder in the path, move its eight folders up one level.

<details>
<summary>Copy-and-paste terminal install for macOS or Linux</summary>

Run this from your project root with `unzip`, `shasum` and a signed-in [GitHub CLI](https://cli.github.com/). For Claude Code, change the destination to `dest=.claude/skills`. The command downloads v1.1.0, checks the release files against their published checksums and stops before copying if a skill name already exists.

```sh
(
  set -eu
  dest=.agents/skills
  stage=$(mktemp -d)
  gh release download v1.1.0 --repo madz/software-factory --dir "$stage" --pattern 'software-factory*' --pattern SHA256SUMS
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

</details>

### ChatGPT

1. [Download the single-skill ZIP](https://github.com/madz/software-factory/releases/download/v1.1.0/software-factory.zip). Leave it zipped.
2. If your workspace supports Skills, open **Plugins → Skills → Add → Upload** and select `software-factory.zip`.
3. Start a new chat and try `Use Software Factory, local only. Add an Undo action.`

### Any assistant without skill installation

[Download the Markdown guide](https://github.com/madz/software-factory/releases/download/v1.1.0/software-factory.md). Attach it to the chat or paste its contents, then add your task. If the assistant can’t access your repository, provide the relevant files and ask it to identify any checks it can’t run.

## How to update Software Factory

Pick your tool below. Each block is self-contained. Paste it into a macOS or Linux terminal with a signed-in [GitHub CLI](https://cli.github.com/). The commands [download the latest release](https://cli.github.com/manual/gh_release_download) without a version number.

**For the eight-skill pack**, run the command from your project root with `unzip` and `shasum` installed. It verifies checksums and moves the eight previous folders to a backup outside your project. Other skills stay in place. Local edits are saved in the backup and must be reapplied manually. If you use a global installation, change only the `dest=` line as shown for your tool.

<details>
<summary><strong>Antigravity and Codex</strong> · Update the eight skills in .agents/skills/</summary>

Both tools share this directory. Run the block once if they use the same installation. For a global installation, use `dest="$HOME/.agents/skills"`. For an Antigravity-only installation under Gemini, use `dest="$HOME/.gemini/config/skills"`.

```sh
(
  set -eu
  dest=.agents/skills
  set -- software-factory factory-design factory-plan factory-swarm factory-build factory-review factory-pr factory-merge
  for name do
    if [ ! -f "$dest/$name/SKILL.md" ] || [ -L "$dest/$name" ]; then
      echo "Expected an installed folder at $dest/$name. No changes made."
      exit 1
    fi
  done
  stage=$(mktemp -d)
  gh release download -R madz/software-factory -p 'software-factory*' -p SHA256SUMS -D "$stage"
  (cd "$stage" && shasum -a 256 -c SHA256SUMS)
  unzip -q "$stage/software-factory-pack.zip" -d "$stage/pack"
  for name do test -f "$stage/pack/$name/SKILL.md"; done
  mkdir -p "$HOME/.local/state/software-factory"
  backup=$(mktemp -d "$HOME/.local/state/software-factory/backup.XXXXXXXX")
  echo "Previous skill folders: $backup"
  for name do
    mv "$dest/$name" "$backup/$name"
    cp -R "$stage/pack/$name" "$dest/$name"
  done
  echo "Updated Software Factory in $dest"
)
```

</details>

<details>
<summary><strong>Claude Code</strong> · Update the eight skills in .claude/skills/</summary>

For a global installation, use `dest="$HOME/.claude/skills"`.

```sh
(
  set -eu
  dest=.claude/skills
  set -- software-factory factory-design factory-plan factory-swarm factory-build factory-review factory-pr factory-merge
  for name do
    if [ ! -f "$dest/$name/SKILL.md" ] || [ -L "$dest/$name" ]; then
      echo "Expected an installed folder at $dest/$name. No changes made."
      exit 1
    fi
  done
  stage=$(mktemp -d)
  gh release download -R madz/software-factory -p 'software-factory*' -p SHA256SUMS -D "$stage"
  (cd "$stage" && shasum -a 256 -c SHA256SUMS)
  unzip -q "$stage/software-factory-pack.zip" -d "$stage/pack"
  for name do test -f "$stage/pack/$name/SKILL.md"; done
  mkdir -p "$HOME/.local/state/software-factory"
  backup=$(mktemp -d "$HOME/.local/state/software-factory/backup.XXXXXXXX")
  echo "Previous skill folders: $backup"
  for name do
    mv "$dest/$name" "$backup/$name"
    cp -R "$stage/pack/$name" "$dest/$name"
  done
  echo "Updated Software Factory in $dest"
)
```

</details>

<details>
<summary><strong>ChatGPT</strong> · Download the latest single-skill ZIP</summary>

```sh
(
  set -eu
  stage=$(mktemp -d)
  gh release download -R madz/software-factory -p 'software-factory.zip' -D "$stage"
  echo "$stage/software-factory.zip"
)
```

The command prints the path to the [new ZIP](https://github.com/madz/software-factory/releases/latest/download/software-factory.zip). Keep it zipped. In [ChatGPT Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), save a copy of any customizations, then use **Plugins → Skills → Add → Upload** to upload the new ZIP. Keep only one active copy. For a managed workspace skill, ask its owner to update it.

</details>

<details>
<summary><strong>Other assistants</strong> · Download the latest Markdown guide</summary>

```sh
(
  set -eu
  stage=$(mktemp -d)
  gh release download -R madz/software-factory -p 'software-factory.md' -D "$stage"
  echo "$stage/software-factory.md"
)
```

Open the printed path and attach or paste the [updated guide](https://github.com/madz/software-factory/releases/latest/download/software-factory.md) in a fresh chat. If you saved the instructions in a project, replace the previous text.

</details>

**Verify the update.** Open a new session and try `Use Software Factory, local only. Show me how you track a plain-text task without writing to GitHub.` For a project install, check that `software-factory/references/issue-tracking.md` exists under the selected skills directory.

**Windows or no CLI?** Download the [latest pack](https://github.com/madz/software-factory/releases/latest/download/software-factory-pack.zip), extract it separately, and move the eight existing folders to a backup outside the skills directory. Copy in the eight new folders. To roll back, move the new folders aside and restore the previous eight from your backup.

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
