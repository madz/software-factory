# Plain task · Validate an entire import

“Reject the customer import if any row is missing a name.” No GitHub issue. Local only. Download the [job preview](job.html) and open it in a browser.

The example owner approves J1 with no partial writes. C1 rejects a missing name with a row number. C2 imports three valid records after correction. A single assistant plans validation before persistence, followed by an integration test that counts real writes. No agents are available, so label the review as self-review.

Choose “Missing name on row 2”, run the import, then fix and retry. Reset and try valid input.

- [Rejected input](proof/job-failed.png) shows the row number and zero simulated writes.
- [Recovery](proof/job-complete.png) shows three simulated writes.

**Example closeout.** Both preview paths work. An actual job needs a disposable database, rollback verification and a replay test for duplicate records. Report the missing environment and keep the PR body local. Do not create an issue.
