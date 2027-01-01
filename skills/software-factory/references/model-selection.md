# Choose the models for a run

Do this before anything else in a new run. Until the user answers, do not list or read project files, run `git status` or any other `git` or GitHub command, look up or create an issue, open the progress board, grill, plan or edit. Only the read-only detection below may run.

## Skip the question only when it is already settled

- **Named in the request** — If the user names a model and effort for every group, or says “defaults” or “use the current model”, detect, confirm in one line and continue. Otherwise ask only about what is missing. A model named without an effort still needs the effort question, unless the user said to use its default.
- **Resume or handoff** — Reuse the recorded choices. Check that each chosen agent and model is still available on this host. Ask again only about groups whose choice is missing or unavailable. If an older record has no effort, use the model's default and say so.
- **Only one model available** — Say so and record it for all three groups. Ask only for effort, if it has levels to choose from.

## Detect what can actually run

1. List the models this host lets you assign to subagents or delegated tasks. Use its own model list or tool options first. This is the most dependable source, and it includes the current model. Collect each model's exact name, version, effort levels and default level. Model names and versions the host states in this session also count.
2. Look for other coding agents on the machine, then run each one found. A command on the path may be a stub with nothing installed behind it. Run the probes in parallel, each with a limit of about 20 seconds and no interactive input.

| Agent | Check that it runs | List models | Hand over a brief |
| --- | --- | --- | --- |
| Claude Code | `claude --version`, `claude auth status` | No list command. Use the exact models the host lists, if any. Otherwise offer the aliases shown under `--model` in `claude --help`. Levels are under `--effort`. | `claude -p --model MODEL --effort LEVEL < brief.txt` |
| Codex | `codex --version`, `codex login status` | `codex debug models`. Where `visibility` is `list`, keep only each `slug`, `description`, `default_reasoning_level` and `supported_reasoning_levels`. The full output is very large. | `codex exec -m MODEL --effort LEVEL - < brief.txt` |
| Antigravity | `agy --version` | `agy models`. Each effort level is listed as its own name. | `agy --model NAME-WITH-LEVEL -p "BRIEF"` |
| Any other agent | Its version command | Its documented list command, found through its help | Its documented non-interactive command |

Commands change between versions. If one fails, check that agent's help once, then mark it as not listable.

- Detection is read-only. Never install, update, sign in, change settings or open credential files. Status output can contain an email address or organization. Report only whether the agent is signed in.
- Offer only agents that responded. List the others with the reason, such as “not signed in” or “stub only”. Never invent a model name. If models cannot be listed, say so and let the user type one.
- A sandbox can block a probe that works outside it. If a check fails for a reason like network, file access or permissions, report “could not check from here”, not “not signed in” or “not installed”. Ask for permission to check outside the sandbox only if the host supports it.
- A listed model can still be refused by the account or a usage limit. Call it “listed”, not “verified”.
- Without a shell, offer the models the host exposes and ask the user about any others.

## List the models, newest first

Show one numbered list before asking, so the user can answer with a number. This example is fictional.

| # | Agent | Model | Version | Effort levels |
| --- | --- | --- | --- | --- |
| 1 | Current host | Model A | 3.2 | low, **medium**, high, max |
| 2 | Current host | Model A | 3.1 | low, **medium**, high |
| 3 | Other agent | Model B | not reported | none offered |

- Put the current host's models first, then each other agent's. Number straight through.
- Within an agent, start with the latest. Use the release date or “latest” label the agent reports, then the version number from high to low, then the agent's own order. Put models with no version last. If an agent offers several makers' models, keep each maker together.
- Show the exact version the agent reports, such as `5.6`, not only a family name. If only an alias is known, show the alias and “latest, version not reported”. Never guess a version from memory.
- Merge entries that differ only by effort, such as `model-a-low` and `model-a-high`, into one row. Keep the exact name for each level so the right one is used later.
- List only the effort levels that model supports and mark its default in bold. Levels differ between models, even within one agent.
- Leave out hidden and internal models. If an agent has more than 10, show the newest 10 and say how many more there are.

## Ask with interactive questions

Use the host's interactive question tool, such as `AskUserQuestion` in Claude Code, so the user picks from choices. Load it first if the host defers its tools. Ask in two short rounds.

**Round 1: models.** Ask all three questions together, one for each group.

| Group | Roles | Recommend |
| --- | --- | --- |
| **Planning** | `factory-grill`, `factory-design`, `factory-plan` | The strongest reasoning model available |
| **Implementation** | `factory-build` and fixes | A capable coding model that can edit files and run the project's tools |
| **Verification and review** | `factory-verify`, `factory-proof`, `factory-review` | A different model from implementation, able to use the real browser or emulator |

**Round 2: effort.** Ask again for each group, offering only the levels its chosen model supports. Start from high for planning, the model's default for implementation, and high for verification and review. Skip a group whose model has no choice of level, and say so.

- Label each model choice with its name, version and agent. Label each effort choice with its level and what the agent says it does.
- Keep model choices newest first and effort choices from low to high. Add “(Recommended)” to one choice in each question, wherever it falls. Base it on what the agents say about their models. If you cannot rank them, recommend the current model and say why.
- Question tools often allow only three or four choices. Always include the recommended model, then the newest from each agent, then the next newest. Say in the question that any other number from the list can be typed. If the tool has no free-text answer, make the last choice “More models” and show the next ones. Treat extra effort levels the same way.
- Some levels make a model start its own helpers or keep working for a long time. Repeat the agent's description and do not recommend them unless the user asks for that.
- Accept “defaults” at any point for every remaining recommendation. The user may also name a model and effort for a single role.

Without a question tool, or if it fails, ask the same two rounds in chat with the numbered list and wait after each. Accept a reply that answers both, such as `plan 1 high, build 3 medium, review 2 high`.

State in the first round that choosing another provider's agent sends it the relevant project files and uses that account's allowance. The choice is consent for this run and that group only. It does not widen the run's scope or permissions. Follow workspace policy even if the user picks a provider it forbids.

Wait for each answer. Silence is not an answer. If nobody can reply, such as in a scheduled run, stop and report that models need to be named in the request. If only effort is missing, use each model's default and say so.

After the last answer, show the three choices in one short summary and continue without another confirmation.

## Record and use the choices

Keep them in the private run record and, when there is one, the JSON ledger. This example is fictional.

```json
{
  "models": {
    "planning": {"agent": "current host", "model": "model-a", "effort": "high"},
    "implementation": {"agent": "other agent", "model": "model-b", "effort": "medium"},
    "verification_review": {"agent": "current host", "model": "model-c", "effort": "high"}
  }
}
```

- The coordinator stays on the model the session started with. A skill cannot switch it. It talks to the user, integrates and writes to GitHub, including `factory-swarm`, `factory-pr` and `factory-merge`. To change the coordinator, the user switches models in the host.
- Run a role directly when its chosen model and effort match the current session. If the effort differs or the session's effort is unknown, delegate the role so the chosen level applies. Otherwise delegate it with a self-contained brief, using the host's own delegation first and the agent's command second. A planning worker drafts questions, designs and plans. The coordinator relays them and collects approval from the user.
- Give each worker the normal permissions for its role. Never add flags that bypass approvals or sandboxing. If a worker cannot edit files, use a browser or run the required tools, report the gap and ask about that group again.
- Pass the chosen effort every time you delegate. If the host's own delegation cannot set it, use the agent's command. If neither can, tell the user before starting that group. Never drop or change the level silently.
- Record the model and effort that actually did each task. Choosing the same model for implementation and review is allowed. Use a fresh context and say that the review is less independent.

If a chosen model fails, is refused or reaches a limit, pause that group's work and ask for a replacement, with a recommendation. Never switch silently. Continue other authorized work. A replacement does not reset attempt or stall counts.
