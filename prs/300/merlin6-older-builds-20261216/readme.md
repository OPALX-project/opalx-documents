# Older Merlin6 OPALX and BeamBeam builds

[Evidence archive](evidence.tar.gz) preserves the original Merlin6 paths, SHA-256 digests, CMake caches, compile and link settings, dependency revisions, executable fingerprints, and historical CTest, MPI and Track-12 run evidence. It includes the original build and Slurm scripts where available.

The cleanup covers three builds under `opalx/`, one each under `opalx-beambeam-validation/` and `opalx-beambeam-validation-20261002/`, and the isolated build under `track12-a1cdd08-explicit-20260819/`. The source checkouts and snapshots, run decks and raw results are on Merlin6 under `/psi/home/adelmann/data/opalx-dev`. The two Git checkouts have local changes. The recorded checkout commits alone cannot identify the exact source used by each historical executable.

The October 2026 BeamBeam snapshot reused dependency sources from the older validation build. To rebuild it after cleanup, obtain those dependencies at the revisions in the manifest and update the FetchContent paths to point to the restored copies. The archived Track-12 records belong to the August explicit-birth snapshot, whose source is in the surviving `source/` directory.

The current [PR #300 A100 diagnostic record](../diagnostics/HDF5_A100_RECHECK_20261216.md) describes the separate active build and run. Both diagnostic directories and the FFA experiment remain on Merlin6.

Archive SHA-256 `0e03f8d49de93a9028d03291e11e94b1843916fae02b86d35c750b8808eca54d`.
