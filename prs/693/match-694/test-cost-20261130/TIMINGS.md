# MATCH timing results

All 59 selected targets passed in Release and Debug, including 24 two-rank targets in each configuration.
Every target completed below 30 seconds. The previous 47 targets remain registered; 12 independent DBA study targets were added.

Configurations ran sequentially on the existing Clang 21.1.8/OpenMP toolchain with `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest -j 8`.
Heavy targets now reserve two CTest CPU slots per rank to prevent oversubscription. MPI launch commands, ranks, numerical tolerances and timeout properties are unchanged.
Times are wall seconds under this scheduling, including process/MPI startup; CUDA/HIP/backend timing remains for CI.

- Release: total 17.77 s; slowest target 3.48 s.
- Debug: total 116.50 s; slowest target 24.66 s.
- One existing conditional GTest skip remains: `OrbitThreaderTest.Cyclotron72ClosedOrbitBenchmark`. No CTest targets or new cases were skipped.

## All selected targets

| Target | Ranks | CPU slots | Previous Debug [s] | Debug [s] | Release [s] |
| --- | ---: | ---: | ---: | ---: | ---: |
| `TestDbaKvSpaceCharge_FiniteBunchLengthConvergesToKvReference` | 1 | 2 | new study | 24.66 | 2.60 |
| `TestDbaKvSpaceCharge_FiniteBunchLengthConvergesToKvReferenceMPI` | 2 | 4 | new study | 24.35 | 2.63 |
| `TestDbaKvSpaceCharge_OuterIterationConvergesToIndependentKvAtFineResolution` | 1 | 2 | new study | 20.08 | 3.48 |
| `TestDbaKvSpaceCharge_OuterIterationConvergesToIndependentKvAtFineResolutionMPI` | 2 | 4 | new study | 19.69 | 3.48 |
| `TestDbaKvSpaceCharge_OuterIterationRecoversZeroCurrentAndConvergesToIndependentKvWithNs` | 1 | 2 | new study | 19.38 | 2.84 |
| `TestDbaKvSpaceCharge_OuterIterationRecoversZeroCurrentAndConvergesToIndependentKvWithNsMPI` | 2 | 4 | new study | 18.82 | 3.09 |
| `TestDbaKvSpaceCharge` | 1 | 2 | 87.69 | 17.30 | 1.80 |
| `TestDbaKvSpaceChargeMPI` | 2 | 4 | 90.30 | 16.97 | 2.02 |
| `TestDbaKvSpaceCharge_ActualDbaHalfMapsAndMidpointKicksConvergeToKvTransportMPI` | 2 | 4 | new study | 16.31 | 1.67 |
| `TestDbaKvSpaceCharge_ActualDbaHalfMapsAndMidpointKicksConvergeToKvTransport` | 1 | 2 | new study | 16.02 | 1.97 |
| `TestOrbitThreader` | 1 | 1 | 14.10 | 13.69 | 1.21 |
| `TestMatchCmdKv_PreservesRetainedCofSnapshotMPI` | 2 | 4 | 201.46 | 10.51 | 1.50 |
| `TestMatchCmdKv_PreservesRetainedCofSnapshot` | 1 | 2 | 201.75 | 10.49 | 1.49 |
| `TestDbaKvSpaceCharge_OuterIterationPreservesActionsAndAgreesForDifferentSeedsAndDampingMPI` | 2 | 4 | new study | 10.44 | 3.30 |
| `TestDbaKvSpaceCharge_OuterIterationPreservesActionsAndAgreesForDifferentSeedsAndDamping` | 1 | 2 | new study | 10.33 | 2.47 |
| `TestMatchCmdKv_FailedRerunsInvalidateResults` | 1 | 2 | 200.88 | 9.84 | 1.22 |
| `TestMatchCmdKv_FailedRerunsInvalidateResultsMPI` | 2 | 4 | 200.68 | 9.84 | 1.25 |
| `TestDbaKvSpaceCharge_OuterIterationKeepsPlaneActionsWhenPositivePhaseOrderIsReversed` | 1 | 2 | new study | 8.47 | 1.72 |
| `TestDbaKvSpaceCharge_OuterIterationKeepsPlaneActionsWhenPositivePhaseOrderIsReversedMPI` | 2 | 4 | new study | 8.25 | 1.45 |
| `TestTransferMapStorageMPI` | 2 | 1 | 7.68 | 7.58 | 0.76 |
| `TestMultiVariateGaussian` | 1 | 1 | 4.16 | 3.97 | 0.79 |
| `TestCyclotronMapCellsMPI` | 2 | 1 | 4.11 | 3.83 | 0.25 |
| `TestCyclotronMapCells` | 1 | 1 | 3.98 | 3.78 | 0.25 |
| `TestSpaceChargeTransportMPI` | 2 | 1 | 3.66 | 3.32 | 0.49 |
| `TestSpaceChargeTransport` | 1 | 1 | 3.66 | 3.26 | 0.45 |
| `TestMultiVariateGaussianMPI` | 2 | 1 | 2.33 | 2.06 | 0.45 |
| `TestOneTurnMap` | 1 | 1 | 0.36 | 0.32 | 0.08 |
| `TestKv` | 1 | 1 | 0.33 | 0.26 | 0.08 |
| `TestKvMPI` | 2 | 1 | 0.27 | 0.21 | 0.09 |
| `TestTPSIntegrationMPI` | 2 | 1 | 0.23 | 0.18 | 0.08 |
| `TestTPSIntegration` | 1 | 1 | 0.22 | 0.18 | 0.08 |
| `TestMatchCmdMPI` | 2 | 1 | 0.23 | 0.17 | 0.08 |
| `TestCyclotronProbeMPI` | 2 | 1 | 0.23 | 0.16 | 0.14 |
| `TestMatchCmd` | 1 | 1 | 0.22 | 0.15 | 0.07 |
| `TestCyclotronProbe` | 1 | 1 | 0.20 | 0.13 | 0.10 |
| `TestCyclotronSectorMPI` | 2 | 1 | 0.16 | 0.12 | 0.08 |
| `TestSpaceChargeMapMPI` | 2 | 1 | 0.15 | 0.11 | 0.08 |
| `TestSpaceChargeMap` | 1 | 1 | 0.15 | 0.11 | 0.08 |
| `TestTpsClosedOrbitMapMPI` | 2 | 1 | 0.14 | 0.10 | 0.07 |
| `TestCyclotronSector` | 1 | 1 | 0.14 | 0.10 | 0.07 |
| `TestTpsClosedOrbitMap` | 1 | 1 | 0.14 | 0.10 | 0.07 |
| `TestCanonicalModes6DMPI` | 2 | 1 | 0.15 | 0.09 | 0.07 |
| `TestTpsLinearTransferMapMPI` | 2 | 1 | 0.12 | 0.09 | 0.07 |
| `TestTpsLinearTransferMap` | 1 | 1 | 0.12 | 0.09 | 0.07 |
| `TestOpalBend` | 1 | 1 | 0.12 | 0.09 | 0.06 |
| `TestTpsLinearMapAlgebraMPI` | 2 | 1 | 0.12 | 0.09 | 0.07 |
| `TestExperimentalBoundarySample` | 1 | 1 | 0.11 | 0.09 | 0.06 |
| `TestMatchedCovariance` | 1 | 1 | 0.12 | 0.09 | 0.07 |
| `TestMatchedCovarianceMPI` | 2 | 1 | 0.13 | 0.09 | 0.07 |
| `TestCanonicalModes6D` | 1 | 1 | 0.12 | 0.09 | 0.07 |
| `TestTransferMapStorageLifecycle` | 1 | 1 | 0.12 | 0.08 | 0.06 |
| `TestTpsLinearMapAlgebra` | 1 | 1 | 0.11 | 0.08 | 0.07 |
| `TestCoordinateSystemTrafo` | 1 | 1 | 0.12 | 0.08 | 0.07 |
| `TestClosedOrbitInitialState` | 1 | 1 | 0.11 | 0.08 | 0.06 |
| `TestClosedOrbitSolver` | 1 | 1 | 0.11 | 0.08 | 0.06 |
| `TestLinearMapEigenAnalysis` | 1 | 1 | 0.12 | 0.08 | 0.06 |
| `TestBorisStepControl` | 1 | 1 | 0.09 | 0.07 | 0.06 |
| `TestAnalytic3DFieldTensor` | 1 | 1 | 0.10 | 0.07 | 0.05 |
| `TestSpaceChargeConfig` | 1 | 1 | 0.09 | 0.07 | 0.06 |

The DBA aggregate is now partitioned, so its shorter individual time is not a standalone production-speedup claim.
`registration-audit-final59.json` verifies one execution per case per rank configuration and unchanged MPI commands.
`coverage-audit-final59.json` verifies all original cases/assertions and NEAR/inequality thresholds are retained.
