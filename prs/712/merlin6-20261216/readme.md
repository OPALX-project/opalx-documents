# Merlin6 Scaling FFA CUDA linkage validation

[OPALX PR #712](https://github.com/OPALX-project/OPALX/pull/712) · Archive prepared 16 December 2026.

The clean-master CUDA suite failed two CTest entries, `TestScalingFFAMagnet` and `TestScalingFFAMagnetMPI`. Job 355570 on A100 passed both entries after the fix, using Release CUDA AMPERE80. Its logs report 29 GoogleTest cases in the serial entry and 29 on each of the two MPI ranks.

The archive includes both CTest XML files, native diagnostic logs, job scripts, historical patch and source hashes. The two modified working-tree files match the merged PR head byte for byte. For an exact historical rebuild, recreate the archived base checkout and apply `fix.patch`, then rebuild the test executables. The original diagnostic executable is represented by its SHA-256 digest.

[Download the evidence](evidence.tar.gz). The embedded `source-manifest.json` records original paths and SHA-256 digests.
