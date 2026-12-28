# Merlin6 FFT2D5 and FFA benchmarks

[OPALX PR #705](https://github.com/OPALX-project/OPALX/pull/705) · Archive prepared 16 December 2026.

Job 355552 was a CUDA comparison of the Scaling FFA unit test before and after PR #705. It exited 1 during the first configuration. Its Slurm script, status table and configuration logs are preserved.

Experiment `opalx-ex-7` completed the one-turn and 100-turn jobs 355534 and 355538 using one A100, one MPI rank and batch size 128. The archive includes native statistics, timings and the existing local phase-analysis JSON for those runs. For the complete method, units, validation and commands, use the master register at `~/git/opalx-ex.md`.

The frozen FFA inputs, Slurm and analysis scripts, and raw HDF5 outputs remain together at `/psi/home/adelmann/data/opalx-dev/opalx-ffa/opalx-ex-7`. Recreate the sibling `checkout` at the exact revision in the archive and rebuild CUDA for AMPERE80 at the path used by the launchers. The archived build configuration pins the dependency revisions and includes the local Kokkos Kernels patch found in the original build. Check for that patch before applying it. The patch removes an unused subview assignment.

[Download the evidence](evidence.tar.gz). The embedded `source-manifest.json` records original paths and SHA-256 digests.
