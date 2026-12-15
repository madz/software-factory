# Release verification

This project distributes instructions and optional offline checks. A structural test verifies packaging, not the judgment of a language model.

## Reproduce the examples

Open [invoice.html](../examples/invoice.html) and [job.html](../examples/job.html) locally. The [issue scenario](../examples/issue-run.md) and [plain task](../examples/text-run.md) link the five captures to the actions they demonstrate. They illustrate a preview, not a production app.

## Reproduce the checks

Use the four commands in the [README](../README.md). The tests build twice in a temporary folder, compare hashes, extract both archives and compare the role bodies and continuation reference against their sources. A synthetic private checkpoint checks that arbitrary files do not enter the archives.
