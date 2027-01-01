# Choose the models for a run

Do this before anything else in a new run. Until the user answers, do not list or read project files, run `git status` or any other `git` or GitHub command, look up or create an issue, open the progress board, grill, plan or edit. Only the read-only detection below may run.

## Skip the question only when it is already settled

- **Named in the request** — If the user names a model for every group, or says “defaults” or “use the current model”, detect, confirm in one line and continue. If they name some groups, ask only about the rest.
- **Resume or handoff** — Reuse the recorded choices. Check that each chosen agent and model is still available on this host. Ask again only about groups whose choice is missing or unavailable.
- **Only one model available** — Say so, record it for all three groups and continue.

## Detect what can actually run

1. List the models this host lets you assign to subagents or delegated tasks. Use its own model list or tool options first. This is the most dependable source, and it includes the current model.
2. Look for other coding agents on the machine, then run each one found. A command on the path may be a stub with nothing installed behind it. Run the probes in parallel, each with a limit of about 20 seconds and no interactive input.

| Agent | Check that it runs | List models | Hand over a brief |
| --- | --- | --- | --- |
| Claude Code | `claude --version`, `claude auth status` | No list command. Offer the aliases shown under `--model` in `claude --help` and label them as aliases. | `claude -p --model MODEL < brief.txt` |
| Codex | `codex --version`, `codex login status` | `codex debug models`. Keep only each `slug` and its effort levels where `visibility` is `list`. The full output is very large. | `codex exec -m MODEL --effort LEVEL - < brief.txt` |
| Antigravity | `agy --version` | `agy models` | `agy --model MODEL -p "BRIEF"` |
| Any other agent | Its version command | Its documented list command, found through its help | Its documented non-interactive command |

Commands change between versions. If one fails, check that agent's help once, then mark it as not listable.

- Detection is read-only. Never install, update, sign in, change settings or open credential files. Status output can contain an email address or organization. Report only whether the agent is signed in.
- Offer only agents that responded. List the others with the reason, such as “not signed in” or “stub only”. Never invent a model name. If models cannot be listed, say so and let the user type one.
- A sandbox can block a probe that works outside it. If a check fails for a reason like network, file access or permissions, report “could not check from here”, not “not signed in” or “not installed”. Ask for permission to check outside the sandbox only if the host supports it.
- A listed model can still be refused by the account or a usage limit. Call it “listed”, not “verified”.
- Without a shell, offer the models the host exposes and ask the user about any others.

## Ask once

Use the host's structured question tool if it has one. Otherwise ask in chat. Show a short table of agents, status and models, then ask for a model for each group. Shorten long lists to the strongest few per agent and say how many more there are. Accept any listed model and an optional effort level.

| Group | Roles | Recommend |
| --- | --- | --- |
| **Planning** | `factory-grill`, `factory-design`, `factory-plan` | The strongest reasoning model available |
| **Implementation** | `factory-build` and fixes | A capable coding model that can edit files and run the project's tools |
| **Verification and review** | `factory-verify`, `factory-proof`, `factory-review` | A different model from implementation, able to use the real browser or emulator |

Put a concrete recommendation first in each group and accept “defaults” for all three. Base it on what the agents say about their models. If you cannot rank them, recommend the current model and say why. The user may also name a model for a single role.

State in the question that choosing another provider's agent sends it the relevant project files and uses that account's allowance. The choice is consent for this run and that group only. It does not widen the run's scope or permissions. Follow workspace policy even if the user picks a provider it forbids.

Then wait. Silence is not an answer. If nobody can reply, such as in a scheduled run, stop and report that models need to be named in the request.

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
- Run a role directly when its chosen model is the current one. Otherwise delegate it with a self-contained brief, using the host's own delegation first and the agent's command second. A planning worker drafts questions, designs and plans. The coordinator relays them and collects approval from the user.
- Give each worker the normal permissions for its role. Never add flags that bypass approvals or sandboxing. If a worker cannot edit files, use a browser or run the required tools, report the gap and ask about that group again.
- Record the model that actually did each task. Choosing the same model for implementation and review is allowed. Use a fresh context and say that the review is less independent.

If a chosen model fails, is refused or reaches a limit, pause that group's work and ask for a replacement, with a recommendation. Never switch silently. Continue other authorized work. A replacement does not reset attempt or stall counts.
