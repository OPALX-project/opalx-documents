# Analytic 3D tensor implementation — validation and publication

Checkout: `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`, base `32663868`. All five source/build files committed and pushed as `bff2b3632169f566351ec1b3382b5bb97f28be6c`; the remote head is verified and the working tree is clean. Issue #694 was updated and read back, with its OPEN state retained.

## Implemented

- `src/SpaceCharge/Analytic3D/FieldTensor.h/.cpp`: host rest-frame electric-gradient tensors from a signed physical total charge [C] and centered SPD spatial covariance [m²]. Uniform spatial ellipsoid uses semiaxes sqrt(5) times the RMS sizes; Gaussian uses its RMS-equivalent force, not its core gradient.
- Shared scale-normalized depolarization integrals, existing LAPACKE principal axes, Kokkos fixed arrays, aspect-ratio partitioning and adaptive Gauss–Kronrod 7/15 quadrature. Default componentwise relative target 1e-10. Returns gradient/error estimates [V/m²] and work counters. Errors explicitly exclude covariance/eigensolver roundoff and physical model error.
- Explicit rejection of invalid inputs, nonpositive numerical eigenvalues, exhausted quadrature and unrepresentable results. Zero charge still validates inputs and returns exact zeros without quadrature.
- Source Doxygen defines equations, normalization, assumptions, units, convergence controls and the distinction between uniform spatial ellipsoid and a classical transverse KV phase-space distribution. Main OPALX Doxygen already includes this directory recursively; no configuration change is needed.

## Validation

- Full configured Release/OpenMP build with Clang 21.1.8: PASS, zero compiler warnings.
- Full CTest suite through the existing MPI launcher: **180/180 PASS**, including **12 multi-rank entries**, 70.61 seconds. See `unit-tests.log`, `test-inventory.json` and `result.json`.
- New test executable: **12/12 GTest cases PASS**. Covers uniform-sphere normalization; independent spherical Gaussian radial force averaging/core-to-RMS ratio; independent triaxial reference and Poisson trace; analytic prolate/oblate limits for RMS size ratios 2, 10, 1000 and 1e6; rotations/permutations and x-z/y-z coupling; degenerate/nearly equal axes; signed charge, size and profile scaling; extreme SI scales; refinement/error estimates; existing LorentzBoost/reference-force agreement at gamma 1, 2, 100; zero charge; invalid inputs and numerical failures.
- Independent SciPy QUADPACK s-integral and radial-average reproduction: PASS. Script `verify_tensor_references.py`, output `independent-references.json`. Gaussian core/RMS ratio: 2.8284271247461907.
- Strict focused analytic Doxygen: PASS, zero warnings. HTML under `opalx-match/build_openmp/docs/analytic3d/html/`.
- clang-format dry-run/Werror and git diff --check: PASS. Diff reviewed against the equations and model boundaries.

Default numerical comparisons allow 2e-10 relative error for a 1e-10 quadrature target. Off-diagonals use a tensor-scale absolute tolerance. The independent Lorentz check budgets both electric-field and E+v×B cancellations using 16*epsilon times their operation scales. This is a test error budget, not a change to existing tracker or tensor tolerances. Initial fixture-only failures and their correction are recorded in HANDOFF.md.

## Scope and remaining risks

This step provides rest-frame RMS tensors only. Existing tracker/PIC behavior is unchanged. The Lorentz transformation is crosschecked using the existing value helper, not reimplemented. No MATCH parser attributes, NS/Strang transport, TPS kicks, periodic solver, distribution generator or particle algorithm was added. Overlap handling is explicitly deferred at the user's request.

Gaussian RMS closure omits nonlinear filamentation/halo and assumes controlled emittances; its full field is not evaluated here. Highly ill-conditioned supplied covariances can amplify eigensolver/input roundoff beyond the quadrature estimate. Tensor evaluation is host-only and has no MPI collectives or Kokkos runtime requirement; MPI validation here is the complete existing integration suite. GPU hardware was not exercised.
