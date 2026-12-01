# Correction: FFT2D5 IPPL backend is historical — 2026-11-26

While explaining the unused SpaceCharge test helper, I initially described
OPALX_FFT2D5_ALGORITHM_USE_IPPL_2D_POISSON_SOLVER as an active optional backend.
Production-code and history inspection shows this is incorrect in this checkout.

The old compile-time comparison path instantiated
ippl::FFTOpenPoissonSolver<VectorField2, ScalarField2>, configured with HOCKNEY and
SOL_AND_GRAD, to solve each transverse 2D slice. Native FFT2D5Poisson supplied an
alternative. The immediately preceding code documented why native was preferred:
cell-integrated logarithmic Green function versus the old point-sampled 2D kernel
and its spacing-independent self value, with thin-beam errors noted in that code.

Commit25f74268997dc90dc4847d11513ac1341b8548cd (2026-11-07),
Refactor FFT2D5 solve stages and remove comparison backend, removed the production
macro definition, OpenSolver2 alias, backend pointer, parameters and conditional
construction/solve paths. Current FFT2D5FieldStorage.cpp:103 unconditionally
constructs FFT2D5Poisson. Its serial and batched paths share the same native
cell-integrated free-space transverse physics, using IPPL fields/FFT infrastructure
and heFFTe transforms.

The macro now occurs only in TestFFT2D5Numerics.cpp (17 conditional directives);
no definition/configuration flag remains in source, CMake or baseline compile flags.
An undefined macro evaluates to zero in #if, so the native test expectations are
active and the old IPPL expectations are unreachable in normal builds.
expectPotential at line629 is used only in a stale positive branch at line2479;
PhiValue is used only by that helper. The active potential test instead uses the
independent referenceGridPotential calculation.

Correct cleanup: remove the obsolete comparison branches while preserving all
currently active native assertions, then delete expectPotential and PhiValue.
My earlier recommendation to guard this helper would preserve a removed option
and should not be followed. Do not restore a production switch. This audit made
no source changes; iterator remains untouched. New cleanup would require focused
SpaceCharge one/multi-rank tests, full suite and unchanged numerical tolerances.
