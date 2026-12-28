# Scaling FFA closed-orbit validation

[OPALX PR #663](https://github.com/OPALX-project/OPALX/pull/663) · Archive prepared 16 December 2026.

The preserved [CPU run note](cof-run-state.md) is dated 5 November 2026 and records the run as pending at that point. It points to `ffa-runs-pr663` for the decks and output. That sibling directory was absent during cleanup, so no closed-orbit outcomes were inferred from the build records.

The working checkout `/psi/home/adelmann/data/opalx-dev/ffa` retains its Git directory and both local branches. The CPU and A100 build trees were removed after the archive was verified. The archive includes the build and configure logs, test output, exact checkout revision, dependency revisions and old executable hashes. Use the archived settings to rebuild before running the CPU or A100 jobs.

[Download the evidence](evidence.tar.gz). The embedded `source-manifest.json` records original paths and SHA-256 digests.
