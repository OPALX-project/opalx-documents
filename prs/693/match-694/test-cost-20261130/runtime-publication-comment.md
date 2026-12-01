## MATCH regression runtimes below 30 seconds

Published [53aaf57c0b](https://github.com/OPALX-project/OPALX/commit/53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e) on `694-add-named-match-command-part1`.

The command tests use a three-bend ring, with phases checked against an independent uniform-KV reference. The DBA fixture and its independent reference are scaled consistently by 1/16, preserving dimensionless physics. Finite-length and NS convergence studies run in separate targets; NS=16 is repeated across the coarse/fine sweeps to retain the refinement check. CTest reserves two CPU slots per MPI rank to avoid oversubscription. MPI launch commands, rank counts, numerical tolerances and timeout properties are unchanged. Only unit tests and their CMake registration changed.

All 19 original GTest cases and 164 original assertion macros remain. Two additional named cases partition existing studies, with one extra source-presence assertion. Each case is selected once per one/two-rank configuration. The related suite grows from 47 to 59 targets.

| Configuration | Passed MATCH-related targets | Two-rank targets | Suite time | Slowest target |
| --- | ---: | ---: | ---: | ---: |
| Debug/OpenMP | 59/59 | 24 | 116.50 s | 24.66 s |
| Release/OpenMP | 59/59 | 24 | 17.77 s | 3.48 s |

Debug comparisons (one rank / two ranks):

| Test | Before [s] | After [s] |
| --- | ---: | ---: |
| Snapshot ownership | 201.75 / 201.46 | 10.49 / 10.51 |
| Failed reruns | 200.88 / 200.68 | 9.84 / 9.84 |
| DBA remaining cases | 87.69 / 90.30 | 17.30 / 16.97 |

The remaining DBA studies are now separate targets; every added target also finishes below 30 s locally. The slowest is the finite-length study at 24.66 s. All coverage/registration audits, formatting and whitespace checks pass. Both builds have no compiler warnings. The existing conditional `OrbitThreaderTest.Cyclotron72ClosedOrbitBenchmark` skip is unchanged; no CTest target or new case is skipped.

Timings use Clang 21.1.8, OpenMP with two threads per rank, and `ctest -j8`; configurations ran sequentially. The committed files were SHA-256 checked against the tested sources. These are local MATCH-related regression results, not a fresh full-project suite run or a production-performance benchmark. **CUDA/HIP timing validation remains for CI.** Overlapping elements remain deferred.
