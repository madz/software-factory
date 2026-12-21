# End-to-end verification example · Web target + Firebase Emulator

Fictional example illustrating a `factory-verify` run on the integrated revision `d24ab81dc57c4fac2a7cd1a3097feec5a88c9c8f` for design D2 ([invoice preview](invoice.html)).

## 1. Contract & local isolation check

- **Execution surface**: Real interactive localhost browser (`http://127.0.0.1:5173`, headed session—not headless/script-only alone). For mobile apps, `factory-verify` similarly drives a real Android Emulator or iOS Simulator connected to the local Firebase Emulator (`10.0.2.2` / `localhost`), local server or explicitly authorized staging server.
- **Config discovered**: `firebase.json` (Auth `127.0.0.1:9099`, Firestore `127.0.0.1:8080`, UI `127.0.0.1:4000`) and `package.json` (`dev:emulated`, `seed:e2e`).
- **Isolation verified**: `FIREBASE_PROJECT_ID=demo-billing-local`, `FIRESTORE_EMULATOR_HOST=127.0.0.1:8080`, `FIREBASE_AUTH_EMULATOR_HOST=127.0.0.1:9099`, `VITE_USE_EMULATORS=true`. No production credentials or production endpoints active.

## 2. Boot, readiness and deterministic seeding

1. Confirmed ports `9099`, `8080`, `4000` and `5173` were free.
2. Started `firebase emulators:start --only auth,firestore --project demo-billing-local` and polled `http://127.0.0.1:4000` until HTTP 200.
3. Started the web target wired to local emulator env vars (`npm run dev:emulated`) and polled `http://127.0.0.1:5173` until ready.
4. Cleared Firestore emulator state (`DELETE http://127.0.0.1:8080/emulator/v1/projects/demo-billing-local/databases/(default)/documents`) and seeded one test user (`billing-qa@example.test`) plus invoice `INV-1042` (`status: "active"`). Confirmed `INV-1042` existed in Firestore before opening the browser.

## 3. Live user-flow and holdout results

| Criterion | Flow & persistence check | Console / network | Expected vs observed | Result |
| --- | --- | --- | --- | --- |
| C1 · Undo restores invoice | Signed in, clicked **Archive**, clicked **Undo**, hard-reloaded page and queried Firestore emulator doc `invoices/INV-1042` | 0 console errors, 0 5xx | Row returned once; Firestore `status == "active"` after reload | passed |
| C2 · Dismiss keeps archived | Archived `INV-1042`, dismissed banner, hard-reloaded and queried Firestore | 0 console errors, 0 5xx | Row stayed hidden; Firestore `status == "archived"` after reload | passed |
| C3 · Failed restore offers Retry | Injected one transient restore error, observed banner + **Retry**, cleared fault, clicked **Retry** and reloaded | 1 expected simulated error, 0 uncaught | Row remained archived until retry succeeded once; persisted active | passed |
| Holdout · Rapid double-click Undo | Triggered Undo twice in 100 ms and verified invoice list count and Firestore doc state | 0 console errors, 0 5xx | Single active invoice record, no duplicate list entry | passed |

## 4. Teardown confirmation

Stopped the web dev server and Firebase Emulator process group cleanly and verified ports `5173`, `8080`, `9099` and `4000` were released with zero orphaned processes. Final visual screenshots were exported into the self-contained [HTML proof report](proof-report.html) via `factory-proof`.
