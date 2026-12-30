# Contributing

1. Start a branch from the current default. Describe the user outcome and a failing example. Use synthetic inputs. Keep live checkpoints, credentials and private screenshots outside the repository.
2. Change one canonical skill in `skills/` where possible. Keep host commands in `docs/providers.md`. Update the role list and packager explicitly for new reference files. For a new packaged script, also update the exact list in `tools/install.py`. Do not commit generated release files.
3. Add a failing test for executable behavior or a reproducible [scenario](tests/scenarios.md) for workflow behavior. [Run the checks](docs/verification.md#reproduce-the-checks) and exercise the affected examples. Compare the packaged editions in clean folders.
4. Explain any change in approvals, retry rules, privacy or merge behavior. Include evidence, remaining limitations and how to undo the change. Distinguish simulated results from live testing.
5. Cite external sources, inspected revision or date, license and changes in [SOURCES.md](SOURCES.md). Preserve required notices. Use original instructions when possible. For [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) material, review redistribution requirements including change notices and applicable NOTICE files. If reuse rights are unclear, link only.

When changing `tools/install.py`, commit the tested installer first. In a second commit, point the README commands and installer links in the README and provider guide at its full commit ID. Test fresh installs, updates, uninstall and backup recovery in a temporary project and a temporary home directory. The skill pack comes from the latest release, so publishing new skills alone needs no installer change.

Contributions are offered under the project's MIT license unless explicitly identified and reviewed otherwise. For a release, verify CI on the reviewed commit, regenerate the three editions in a clean checkout and publish only the three named files plus their checksum manifest. Verify the tag and download before recommending installation.

To publish, add `docs/releases/vX.Y.Z.md` with a `# Title` line followed by the release text. After it is merged, open **Actions → Release → Run workflow** on `main` and enter the version. The workflow repeats the checks, builds twice, compares the uploaded files and then publishes them. It never starts by itself and it stops if that version already exists, including as a draft.
