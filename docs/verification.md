# Release verification

This project distributes instructions and optional offline checks. A structural test verifies packaging, not the judgment of a language model.

## Reproduce the examples

Open [invoice.html](../examples/invoice.html) and [job.html](../examples/job.html) locally. The [issue scenario](../examples/issue-run.md) and [plain task](../examples/text-run.md) link the five captures to the actions they demonstrate. They illustrate a preview, not a production app.

## Reproduce the checks

From a source checkout, run these commands with Python 3.11 or newer.

```sh
python3 -m unittest discover -s tests -v
python3 tools/check.py check-run examples/snapshot.json
python3 tools/check.py check-merge examples/snapshot.json
python3 tools/package.py
```

The tests build twice in a temporary folder, compare hashes, extract both archives and compare the role bodies and both coordinator references against their sources. A synthetic private checkpoint checks that arbitrary files do not enter the archives.

## First release observations · 15 December 2026

| Check | Observation | Limit |
| --- | --- | --- |
| Chromium at 920 and 360 pixels wide | Archive, Undo, dismissal, failed restore, Retry, Reset, invalid import and corrected import passed. No external requests were observed. | Interactive examples only |
| Independent handoff exercise | A fresh assistant received only the first [continuation prompt](../examples/continuation.md). It identified the first PR lookup, the untracked test, the user's unrelated notes, the draft-only boundary and the unverified results. | Simulated transfer within one model provider |
| Offline commands | Both accept the fictional complete snapshot. Tests reject stale approval, wrong head, overlapping paths, exhausted attempts, absent proof and incomplete checks. | No command can establish live permissions or CI freshness |
| Editions | Both ZIPs extracted. The Markdown guide contains the role instructions and handoff. Repeated builds produced identical bytes. | Tests cover distribution structure and content, not every model's behavior |

The [manual scenarios](../tests/scenarios.md) describe expected behavior for mock GitHub responses. No live user PR or merge queue was used to exercise them. Provider setup follows the linked documentation. Native discovery, quota signals and end-to-end runs inside Claude Code, Antigravity, ChatGPT and Codex were not independently certified. Use the [GitHub Actions runs](https://github.com/madz/software-factory/actions/workflows/verify.yml) for the CI outcome on each commit.

## Review follow-up

The independent review identified an existing-branch update gap, a missing record of the prior and intended PR body and incomplete instructions in the prompt for a recipient without the pack. The revised procedures cover these cases and explicitly hold approval when issue context is incomplete. Scenarios 8–11 exercise the decisions using fictional inputs. The offline checker compares revision labels. A person or agent still needs to compare the approved preview and actual behavior.


## Issue tracking in v1.1.0

[Scenarios 12–16](../tests/scenarios.md) cover creating one tracker from text, reusing an issue, recovering from uncertain writes, posting evidence and respecting scope. The automated tests check both templates, required handoff fields, the presence of the tracking procedure in all editions and reproducibility. Live issue creation and comment posting are outside these tests.
