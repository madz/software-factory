# Undo an accidental invoice archive

Illustrative local draft. The links below are for this repository's examples. Use reviewer-accessible links on the actual PR.

<!-- software-factory:start -->
## What changes for people

People can restore an invoice without leaving the list. Undo stays available until dismissed. A failed restore leaves the invoice archived and offers Retry.

## How it works

The proposed UI keeps the recovery action until restoration succeeds or the user dismisses it. The archive service remains authoritative.

## Evidence

| Item | What it shows | Result |
| --- | --- | --- |
| [D2 preview](invoice.html) | Download and try the proposed interaction | Simulated design preview |
| [Browser capture](proof/retry.png) | Retry is visible after failure | Observed in preview only |
| [Booted E2E verification](e2e-verify.md) | Web target + Firebase Emulator seeded flow, reload persistence and teardown | Example `factory-verify` run |
| [Visual HTML proof report](proof-report.html) | Self-contained HTML proof artifact with inline final E2E capture | Example `factory-proof` export |
| Restore across reload (target app) | Archive, undo, hard-reload and assert persisted state | Required before promotion |

## Review notes

Hold promotion until the integrated app passes the reload and retry checks. Retain the existing restore screen as a fallback. Related to the fictional billing issue #42.
<!-- software-factory:end -->
