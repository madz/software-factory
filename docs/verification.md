# Release verification

This project distributes instructions and optional offline checks. A structural test verifies packaging, not the judgment of a language model.

## Reproduce the examples

Open [invoice.html](../examples/invoice.html) and [job.html](../examples/job.html) locally. The [issue scenario](../examples/issue-run.md) and [plain task](../examples/text-run.md) link the five captures to the actions they demonstrate. They illustrate a preview, not a production app.

## Reproduce the checks

From a source checkout, run these commands with Python 3.10 or newer.

```sh
python3 -m unittest discover -s tests -v
python3 tools/check.py check-run examples/snapshot.json
python3 tools/check.py check-merge examples/snapshot.json
python3 tools/check.py check-loop examples/snapshot.json
python3 tools/board.py examples/run-in-progress.json -o examples/board.html
git diff --exit-code examples/board.html
python3 tools/package.py
```

The tests build twice in a temporary folder, compare hashes, extract both archives and compare the role bodies and all four coordinator references against their sources. A synthetic private checkpoint checks that arbitrary files do not enter the archives.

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

## Completion loop and E2E verification in v2.0

[Scenarios 17–21](../tests/scenarios.md) cover strict completion-loop enforcement, the 3-strike stall circuit breaker, anti-test-gaming audits, booted `factory-verify` E2E verification against Firebase Emulator Suite (see [e2e-verify.md](../examples/e2e-verify.md)) and fail-closed production-endpoint aborts. Automated tests verify the pack, backward-compatible installer upgrades in `tools/install.py`, deterministic packaging of `factory-verify` and `references/completion-loop.md`, and `tools/check.py check-loop` exit codes (`0`, `1`, `2`, `3`).

## Visual HTML proof reports and plain-English plans

[Scenarios 22–24](../tests/scenarios.md) cover `factory-proof` final E2E screenshot capture, redaction gating, self-contained HTML report export (see [proof-report.html](../examples/proof-report.html)), dual sharing in chat and on the linked GitHub issue, and automatic plain-English plan summaries in `factory-plan`. Automated tests verify the pack, backward-compatible installer upgrades in `tools/install.py`, zero external links in `examples/proof-report.html`, and `proof` validation in `tools/check.py check-loop`.

## Decision-tree grilling, high-fidelity mockups and real-surface E2E

[Scenarios 25–27](../tests/scenarios.md) cover product-matched HTML mockups in `factory-design`, real localhost browser / phone emulator E2E execution in `factory-verify`, and decision-tree grilling with proactive improvement ideas (`factory-grill`). Automated tests verify the 11-skill pack, backward-compatible 8-, 9- and 10-skill → 11-skill upgrades in `tools/install.py`, `execution_surface` / `backend_target` validation in `tools/check.py`, and reproducible packaging across all three editions.

## Model selection

[Scenarios 31–34](../tests/scenarios.md) cover detection, the question, recorded choices and unavailable models. Automated tests check that the step comes first, that all editions include the procedure and that both handoff prompts carry the choices. On Windows, one-word prompts sent with the documented commands returned a reply from Claude Code, Codex and Antigravity. In three Claude Code trials with the skill loaded as by a slash command, detection and the question came before any project access. When told to open the skill file by path instead, two of three Claude Code trials ran a `git` command alongside that first read. Two Codex trials asked first. Full runs split across providers were not tested.

## Progress board

[Scenarios 28–30](../tests/scenarios.md) cover review notes, hosts without the board tool and the public summary. Automated tests cover status rules, agreement with `check-loop`, incomplete and malformed runs, escaping, refused output paths, watch mode, history, the public summary, the index and running the board from an installed pack. In Chromium at 1280 and 360 pixels wide, light and dark, selection, filters, search, keyboard use, notes, copying, refresh, the timeline, changes since review and index links passed on the fictional example with no console errors or network requests. Other browsers and screen readers were not tested.
