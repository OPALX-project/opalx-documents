# Local MATCH test timings

Source: `/Users/adelmann/git/opalx-match`, commit `5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0`.
Existing Clang 21.1.8 OpenMP builds: Release `build_openmp`, Debug `build`.
Configurations ran sequentially; each CTest invocation used `-j 8`, `OMP_NUM_THREADS=2`,
`OMP_PROC_BIND=false` and the existing MPI launcher. Times are wall seconds and include
test-process/MPI startup and concurrent target execution; these are not isolated benchmarks.
No source, numerical tolerance, timeout or launch pattern was changed.

- Release: 47/47 passed, 18 two-rank targets; total 16.63 s; 0 targets at or above 30 s.
  Existing conditional GTest skip: `OrbitThreaderTest.Cyclotron72ClosedOrbitBenchmark`.
- Debug: 47/47 passed, 18 two-rank targets; total 201.77 s; 6 targets at or above 30 s.
  Existing conditional GTest skip: `OrbitThreaderTest.Cyclotron72ClosedOrbitBenchmark`.

## All selected targets

| CTest target | MPI ranks | Release [s] | Debug [s] | Debug below 30 s |
| --- | ---: | ---: | ---: | :---: |
| `TestMatchCmdKv_PreservesRetainedCofSnapshot` | 1 | 13.38 | 201.75 | **NO** |
| `TestMatchCmdKv_PreservesRetainedCofSnapshotMPI` | 2 | 13.42 | 201.46 | **NO** |
| `TestMatchCmdKv_FailedRerunsInvalidateResults` | 1 | 12.33 | 200.88 | **NO** |
| `TestMatchCmdKv_FailedRerunsInvalidateResultsMPI` | 2 | 12.45 | 200.68 | **NO** |
| `TestDbaKvSpaceChargeMPI` | 2 | 16.61 | 90.30 | **NO** |
| `TestDbaKvSpaceCharge` | 1 | 16.48 | 87.69 | **NO** |
| `TestOrbitThreader` | 1 | 1.33 | 14.10 | yes |
| `TestTransferMapStorageMPI` | 2 | 0.85 | 7.68 | yes |
| `TestMultiVariateGaussian` | 1 | 0.83 | 4.16 | yes |
| `TestCyclotronMapCellsMPI` | 2 | 0.30 | 4.11 | yes |
| `TestCyclotronMapCells` | 1 | 0.27 | 3.98 | yes |
| `TestSpaceChargeTransport` | 1 | 0.43 | 3.66 | yes |
| `TestSpaceChargeTransportMPI` | 2 | 0.52 | 3.66 | yes |
| `TestMultiVariateGaussianMPI` | 2 | 0.48 | 2.33 | yes |
| `TestOneTurnMap` | 1 | 0.09 | 0.36 | yes |
| `TestKv` | 1 | 0.10 | 0.33 | yes |
| `TestKvMPI` | 2 | 0.13 | 0.27 | yes |
| `TestCyclotronProbeMPI` | 2 | 0.18 | 0.23 | yes |
| `TestTPSIntegrationMPI` | 2 | 0.10 | 0.23 | yes |
| `TestMatchCmdMPI` | 2 | 0.13 | 0.23 | yes |
| `TestTPSIntegration` | 1 | 0.10 | 0.22 | yes |
| `TestMatchCmd` | 1 | 0.12 | 0.22 | yes |
| `TestCyclotronProbe` | 1 | 0.13 | 0.20 | yes |
| `TestCyclotronSectorMPI` | 2 | 0.10 | 0.16 | yes |
| `TestSpaceChargeMapMPI` | 2 | 0.10 | 0.15 | yes |
| `TestCanonicalModes6DMPI` | 2 | 0.09 | 0.15 | yes |
| `TestSpaceChargeMap` | 1 | 0.09 | 0.15 | yes |
| `TestTpsClosedOrbitMapMPI` | 2 | 0.09 | 0.14 | yes |
| `TestTpsClosedOrbitMap` | 1 | 0.08 | 0.14 | yes |
| `TestCyclotronSector` | 1 | 0.08 | 0.14 | yes |
| `TestMatchedCovarianceMPI` | 2 | 0.09 | 0.13 | yes |
| `TestTpsLinearTransferMapMPI` | 2 | 0.09 | 0.12 | yes |
| `TestCanonicalModes6D` | 1 | 0.07 | 0.12 | yes |
| `TestTpsLinearMapAlgebraMPI` | 2 | 0.08 | 0.12 | yes |
| `TestOpalBend` | 1 | 0.08 | 0.12 | yes |
| `TestLinearMapEigenAnalysis` | 1 | 0.07 | 0.12 | yes |
| `TestTpsLinearTransferMap` | 1 | 0.08 | 0.12 | yes |
| `TestCoordinateSystemTrafo` | 1 | 0.07 | 0.12 | yes |
| `TestTransferMapStorageLifecycle` | 1 | 0.07 | 0.12 | yes |
| `TestMatchedCovariance` | 1 | 0.08 | 0.12 | yes |
| `TestExperimentalBoundarySample` | 1 | 0.08 | 0.11 | yes |
| `TestClosedOrbitInitialState` | 1 | 0.07 | 0.11 | yes |
| `TestTpsLinearMapAlgebra` | 1 | 0.08 | 0.11 | yes |
| `TestClosedOrbitSolver` | 1 | 0.07 | 0.11 | yes |
| `TestAnalytic3DFieldTensor` | 1 | 0.07 | 0.10 | yes |
| `TestBorisStepControl` | 1 | 0.07 | 0.09 | yes |
| `TestSpaceChargeConfig` | 1 | 0.08 | 0.09 | yes |

Exact selection is in `selection.json`; raw timings are in `timings.csv`, JUnit XML and full LastTest logs.
