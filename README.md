# Software Factory

Turn a task or a GitHub issue into a reviewed pull request. Approve the behavior in a clickable HTML preview, verify the real change, and carry unfinished work to another assistant without starting over.

[Download the eight skills](https://github.com/madz/software-factory/releases/download/v1.0.0/software-factory-pack.zip) · [Get one uploadable skill](https://github.com/madz/software-factory/releases/download/v1.0.0/software-factory.zip) · [Download the pasteable guide](https://github.com/madz/software-factory/releases/download/v1.0.0/software-factory.md)

## Start in one minute

**No installation.** Paste the Markdown guide into any assistant with your task. If the guide is too long for the chat, attach it as a file. A chat without repository tools can produce a plan, HTML, a draft and a handoff. It must identify what it could not run.

**Project install.** Extract the full pack into `.agents/skills/` for Antigravity or Codex, or `.claude/skills/` for Claude Code. Keep the eight directories together. If your ChatGPT workspace supports Skills, upload the single-skill ZIP. Pick one edition to avoid duplicate names. See [setup, updates and removal](docs/providers.md).

Try one prompt at a time.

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

Replace the sample issue or append your task. Plain descriptions need no GitHub issue. An explicit full run can publish and merge within the authority you grant. Use **local only**, **draft only** or **ready only** to set a smaller boundary. Approving a mockup alone grants no GitHub rights. Repository protections and host permissions still apply.

## Running out of context?

```text
Prepare a handoff to Codex now. Give me one prompt to paste, the exact stopping point, the remaining plan and a checklist of files to carry over.
```

The coordinator also does this when it sees a limit warning with work left. It saves a private `CONTINUE.md` when possible or returns the text in chat. With a shared checkout, paste it in the next assistant. For another computer or ChatGPT, attach the listed, reviewed files, including any changes that exist only locally. The receiver first verifies the workspace, permissions and uncertain writes.

A provider may hide usage or end the session without warning. Use the latest rolling checkpoint in that case. No automatic provider switch or background file transfer occurs. See the [Claude Code to Codex and ChatGPT examples](examples/continuation.md).

## How the skills work together

| Skill | What it returns |
| --- | --- |
| [software-factory](skills/software-factory/SKILL.md) | Scope, shared record, checkpoints, a final report and any handoff |
| [factory-design](skills/factory-design/SKILL.md) | Issue context, focused questions, acceptance criteria, clickable HTML and an explicit decision |
| [factory-plan](skills/factory-plan/SKILL.md) | Steps tied to dependencies, risks, ownership and proof |
| [factory-swarm](skills/factory-swarm/SKILL.md) | Isolated assignments or the same work in sequence, with one bounded retry |
| [factory-build](skills/factory-build/SKILL.md) | Tested changes, screenshots or logs and comparison with the approved preview |
| [factory-review](skills/factory-review/SKILL.md) | Findings, fixes and retest results for the integrated revision |
| [factory-pr](skills/factory-pr/SKILL.md) | One readable draft with user impact, labeled evidence and issue linkage |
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
