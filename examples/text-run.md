# Plain task · Validate an entire import

> Use Software Factory to reject an entire customer import if any row is missing a name. Stop at a draft PR.

This is a fictional walkthrough. All issue numbers and progress entries are examples. No live GitHub writes are needed to try the [interactive preview](job.html). Download it and open it locally.

## Tracking issue

The coordinator confirms the intended repository, checks for an existing tracker and opens **example/billing#48**. It returns the URL and saves it with the run. One issue follows the work across assistants.

**Reject customer imports with missing names**

People should be able to fix an invalid row without having to undo a partial import.

- [ ] C1. Identify the invalid row and write zero records.
- [ ] C2. Import all three valid records after correction.

The initial plan is to validate all names before persistence. Confirm the failure flow with the owner, then test the write count in an isolated database.

## Progress comments on the same issue

### Design approved

J1 covers C1 and C2. The owner chose to reject the entire batch on an invalid name.

**Evidence** — The [job mockup](job.html) lets reviewers select a row with a missing name, run the import and retry.

**Next step** — Verify both paths and check the real job against the approved behavior.

### Preview verified · integration blocked

The two simulated paths behaved as expected. The test database is unavailable, so the product’s write count remains unverified.

- [Rejected input](proof/job-failed.png) shows row 2 and zero simulated writes.
- [Recovery](proof/job-complete.png) shows three simulated writes after correction.

**Next step** — Obtain a disposable database, run the rollback and replay checks and post a redacted result with the tested commit. Carry issue #48 and the last confirmed comment into any handoff.

### Draft prepared

After internal review, the coordinator links the existing tracker in the draft and posts the draft URL back to the issue. In this example the draft is #52. Keep it in draft and leave #48 open because verification is incomplete and the user requested a draft-only run.

## Other starting conditions

- With a supplied #48, read the issue and all comments. Skip issue creation.
- With “local only” or “no issue tracking”, skip issue and comment writes. Keep private progress notes.
- With issue access unavailable, return a ready-to-post local draft, explain the limitation and reconcile before retrying.
