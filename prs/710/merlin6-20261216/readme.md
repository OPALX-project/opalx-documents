# Merlin6 collective RK4 FFA check

[OPALX PR #710](https://github.com/OPALX-project/OPALX/pull/710) · Archive prepared 16 December 2026.

Job 355539 was cancelled before tracking. The PR #710 collective RK4 guard rejects `RING` topology for this benchmark. The original decks and launcher remain in `/psi/home/adelmann/data/opalx-dev/opalx-ffa/opalx-ex-7/master-rk4`, alongside the parent experiment's frozen inputs and analysis script.

The archive records the exact checkout, dependency revisions, original configuration, Slurm cancellation and the same local Kokkos Kernels patch as the PR #705 build. An exact rebuild at the recorded revision retains the topology restriction.

[Download the evidence](evidence.tar.gz). The embedded `source-manifest.json` records original paths and SHA-256 digests.
