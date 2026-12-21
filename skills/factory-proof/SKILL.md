---
name: factory-proof
description: Use after factory-verify passes on the integrated revision to capture final live end-to-end screenshot proof of implemented criteria (such as a UI or button change), redact sensitive data, export a self-contained HTML proof report artifact, and share it in chat and on the linked GitHub issue when authorized.
license: MIT
---

# Export and share visual E2E proof

Require a passing `factory-verify` verdict on the exact integrated revision (`HEAD` plus uncommitted diff fingerprint when local), the approved design revision and frozen acceptance criteria (`C1..Cn`). Never generate visual proof from a design mockup preview or a stale commit. If `factory-verify` did not pass on the current revision, stop and return to `factory-verify`.

## 1. Capture final-state live screenshots

1. Use the real running app from the final `factory-verify` pass in the **real localhost browser or phone emulator/simulator** (connected to the local Firebase Emulator, local server or explicitly authorized staging server—never headless-only synthetic renders or design mockups) before teardown to capture clear screenshots showing each visible implemented change (for example, an updated button label/style, post-action state, hard-reload persisted state and error/recovery state).
2. For non-UI changes (APIs, CLIs, jobs), capture a clean rendered state summary or sanitized command/output transcript card alongside persistent-store assertions.
3. Label every capture with its criterion ID, tested revision (`HEAD`, plus uncommitted diff fingerprint when local), environment and exact user action observed.

## 2. Enforce the redaction and privacy gate

Inspect every screenshot, DOM snapshot, log excerpt and metadata field before exporting or sharing:

- Confirm zero credentials, API keys, auth tokens, session cookies, personal data (PII), internal hostnames or local machine filesystem paths appear in any shareable artifact.
- If sensitive data is detected, **block export and sharing immediately**. If the leak came from product code (such as an app UI toast or production log emitting a token), reopen `factory-build` and `factory-verify` to fix the security defect—never mask a product bug only in the screenshot. If it came from test harness output, redact/mask or re-capture with synthetic fixture data and re-check until clean.
- Keep raw unredacted captures strictly private outside tracked project files.

## 3. Export a self-contained HTML proof report

Generate one standalone HTML report file (saved in a private per-run artifact location outside tracked project files, such as `.factory/proof-<short-sha>.html` or the host's artifact directory) that opens offline in any browser:

- **Zero external dependencies**: embed screenshots inline as `data:` URIs (base64 PNG/WebP or inline SVG) and inline all CSS; include zero `http://` or `https://` `src`/`href` asset links.
- **Required sections**:
  1. **Header & verdict**: run/feature title, approved design revision, exact tested revision (`HEAD`, plus uncommitted diff fingerprint when local), overall status (`PASSED`), verifier mode (`independent` or `self-verified`) and timestamp.
  2. **Environment & safety summary**: real execution surface (`localhost` browser or phone emulator/simulator), backend target (local Firebase Emulator, local server or authorized staging), seeded fixture summary, console/5xx error count (`0`) and confirmed teardown + clean tree.
  3. **Visual proof gallery**: live final E2E captures only (never design mockup screenshots), each labeled with criterion ID and expected-vs-observed caption.
  4. **Criteria & holdout table**: every approved criterion `C1..Cn` plus holdout check(s), observed behavior, backend persistence check and `passed` status.
  5. **Sanitized command / log excerpt**: brief redacted reproduction steps so a reviewer can repeat the check.

Verify the exported HTML file is readable, non-empty, contains zero external asset links and contains zero secrets or local paths.

## 4. Share in chat and on the linked GitHub issue

1. **Always share in chat**: present a concise plain-English proof summary (what was verified visually and functionally, tested revision, and zero console/network errors) together with a direct clickable link to the exported HTML proof report artifact (and inline screenshot preview when supported; in a chat-only host without local file links, return the complete sanitized HTML block with save-and-open instructions).
2. **Share on the linked GitHub issue when available and authorized** (coordinator only):
   - Honor **local only** and **no issue tracking** strictly—make zero remote writes and state that sharing stayed local.
   - In a full pipeline run, wait for `factory-review` to clear redaction and anti-gaming checks before posting to a public issue so an unreviewed leak is never published.
   - When a canonical tracking issue is linked and GitHub writes are permitted, refresh the issue first and post one concise milestone comment using the `issue-tracking.md` format with a unique idempotent marker (`<!-- software-factory:update:TASK_KEY:EVENT_KEY -->`), the tested revision, the criterion/visual proof summary, and either a reviewer-accessible artifact link (such as a release/CI/PR asset URL verified accessible to the issue audience) or a safe redacted proof excerpt. Never post local file paths, raw unredacted captures or private transcripts to a public issue.
   - If GitHub access fails or is unavailable, save the sanitized comment as a pending local draft with its event key, report the gap in chat and reconcile before retrying.

Return the HTML proof report path, SHA-256 digest, redaction status, chat share confirmation and GitHub issue comment URL (or `local-only` / `pending-draft` status) to the coordinator for `factory-review` and `factory-pr`.
