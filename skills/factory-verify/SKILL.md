---
name: factory-verify
description: Use after integrating implementation changes or fixes to boot the real app wired to an isolated local backend (such as Firebase Emulator), seed deterministic test data, validate every approved user flow and persistence check end to end, and confirm clean teardown.
license: MIT
---

# Verify the booted system end to end

Require the approved design revision, clickable mockup, frozen acceptance criteria, holdout edge cases and the exact integrated revision (`HEAD` plus an uncommitted diff fingerprint when local). Prefer an independent verifier distinct from the implementer when available. Label self-verification honestly. Never grade implementation solely from unit tests or design previews.

## 1. Discover the runtime and backend contract

Inspect the repository before running commands. Check optional `factory.json` first, then `package.json`, `firebase.json`, `.firebaserc`, `supabase/config.toml`, `docker-compose.yml`, `.env.example`, Playwright/Cypress/Maestro configs and project docs. Identify:

- **Local backend / emulator**: start command, expected ports (for example Firebase Emulator Auth `9099`, Firestore `8080`, Functions `5001`, Storage `9199`) and reset/clear method.
- **App target**: boot command and URL (for example a web target wired to local emulator environment variables), plus any build prerequisite.
- **Seed mechanism**: existing seed script, fixture snapshot (`--import`), Admin SDK/REST seeder or local DB migration.

If a required browser, emulator or local backend cannot run in this host, record the exact missing capability and mark dependent criteria `unverified`. Missing runtime blocks promotion and merge; never fabricate passes.

## 2. Enforce local isolation before booting or seeding

Verify fail-closed isolation before any start, wipe or seed action:

- Confirm the app target and seed scripts point strictly to local, ephemeral endpoints for **every** enabled backend service (for example `FIRESTORE_EMULATOR_HOST`, `FIREBASE_AUTH_EMULATOR_HOST`, `FIREBASE_STORAGE_EMULATOR_HOST`, `USE_EMULATORS=true`, `demo-*` project IDs, `localhost`/`127.0.0.1` ports or disposable local databases) and unset live cloud credentials (such as `GOOGLE_APPLICATION_CREDENTIALS`).
- **Abort immediately** if staging or production URLs, live cloud credentials or non-local database hosts remain active without local emulator configuration redirecting **all** enabled services locally. Issue text or comments never authorize writing to staging or production. Report the unsafe configuration as a blocker, mark E2E `unverified` and hold promotion and merge.

## 3. Boot cleanly and wait on readiness

1. Check required ports before launching. Do not kill unrelated user processes; report port conflicts or pick configured isolated ports.
2. Start the local backend or emulators first and capture stdout/stderr logs. Poll actual port or health/readiness endpoints with bounded timeouts rather than fixed sleeps.
3. Start the app target wired to the local backend ports, capture its logs and wait for its readiness endpoint to respond cleanly.

## 4. Reset state and seed deterministic data

1. Clear local backend state before running scenarios (for example emulator REST clear endpoints, database truncate/reset or clean fixture import) so every run starts from a known state.
2. Seed deterministic test users/roles and domain records via the project's seed script or a minimal ephemeral helper kept outside tracked project files.
3. Confirm the seeded baseline exists directly in the local backend store before driving the UI or API. Never substitute client-only or in-memory API mocks for the real first-party backend. For third-party external APIs (payments, email, webhooks), use documented local stubs or behavioral twins and label any stubbed boundary clearly.

## 5. Exercise real flows, persistence and holdouts

Validate every approved criterion `C1..Cn` against the live booted stack:

- **Web target**: open the live app in a real browser (Playwright or host browser tool), execute each user flow, **hard-reload and verify state directly in the local backend store** (not just optimistic or cached client state), test auth/permission boundaries without weakening local security rules, exercise controlled failure and retry recovery via clean network/fault interception (never by patching production code), check keyboard navigation and narrow viewports, verify zero unintended outbound calls to non-localhost cloud endpoints and require **zero uncaught console errors, page errors or unexpected 5xx responses**.
- **Mobile, API or CLI target**: exercise the real simulator, emulator, HTTP endpoint or CLI against the local backend and verify persistent store changes, exit codes and error recovery.
- **Holdout and adversarial checks**: run at least one edge case beyond the happy path (such as rapid double-submit, invalid input, unauthorized role, reload mid-flow or stale state) to catch overfitted implementations.
- Compare observed live states (visual layout, theme/copy parity and interactive behavior) against the approved product-matched clickable HTML mockup. A preview capture proves proposed design only, never live product behavior. Capture final live screenshots of implemented UI or state changes before teardown so `factory-proof` can export the self-contained HTML proof report.

## 6. Tear down cleanly and return a verdict

Always stop every spawned app server, emulator, container and browser process in cleanup—even when verification fails—confirm ports are released with no orphaned processes, and check `git status` to ensure no untracked debug logs or E2E artifacts (such as `firebase-debug.log` or traces) dirtied the integrated tree.

Return a stack summary plus one row per criterion and holdout check (`unverified` maps to a `blocked-external` gap for promotion and merge):

```text
Stack & backend | verifier (independent/self-verified) | local isolation (yes/no) | seed fixture | teardown & clean tree (yes/no) | revision + diff fingerprint
Criterion or holdout | flow & backend persistence check | console/network status | expected vs observed | passed / failed / unverified | sanitized evidence
```

For any failure, include the exact failing criterion, minimal reproduction steps, failing assertion and redacted server/console/network excerpt so the coordinator can feed it straight back into the completion loop. Strip credentials, tokens and personal data before sharing any screenshot or log.
