### Transverse fixed-current KV outer iteration — host solver implemented

Implemented and pushed in [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9), included in PR #699.

- [x] `TransverseKvMatcher` host snapshot built from the existing isolated-field `SpaceChargeTransportPlan`, reusing actual external half-maps and physical slice lengths without retracing rays during the density iteration.
- [x] Direct uncoupled 4D coasting-KV transport at fixed current and reference energy. Extract the fixed-delta, fixed-arrival transverse blocks from the **section-slope drafts** and convert momenta to canonical p/(mc). Cropping the full common-time canonical 6D map would impose a different longitudinal gauge constraint and is avoided.
- [x] Recompute RMS widths at each actual midpoint and apply TPS shears using `K=2*I/(I_A*U^3)`, `Sx=K/[2*X*(X+Y)]`, `Sy=K/[2*Y*(X+Y)]`, `dpi_i=h*U*S_i*q_i`. Current is a nonnegative magnitude in amperes; no arbitrary bunch length, charge conversion or longitudinal reset is introduced.
- [x] `MatchedCovariance::computeCanonical()` reuses the existing linear spectrum, symplectic normalization, SPD and periodicity calculation. The COF entry retains its reference conversion and energy validation. An equivalence regression checks the shared linear calculation.
- [x] Zero-current or optional SPD shape seed; damped Twiss beta/alpha updates preserve prescribed normalized RMS x/y emittances [m], without pi. Plane labels survive reversal of positive-imaginary eigenphase ordering.
- [x] Both nonlinear period residual and frozen-map update residual must pass, followed by a fresh transport and inner solve. Defaults: damping 0.5, maximum 128 iterations, residual ceilings 1e-8 in the documented diagonally scaled Frobenius metric. Iteration history/evaluation counts and explicit `Converged` / `IterationLimit` / `RejectedMap` statuses are returned. Failures publish no solution and do not prove nonexistence of a match.
- [x] Doxygen equations, units, scope, source/header registration and regression coverage on one/two MPI ranks. Existing MATCH acceptance, tracker/FD settings and timeouts are unchanged.

The caller supplies a static lattice and explicitly identifies equivalent local entrance/exit coordinates, such as one verified DBA symmetry cell. Initial scope requires aligned sections, fixed reference momentum, zero normal B and uncoupled x/y motion; resolved skew coupling is rejected. Numerical convergence and stable frozen particle modes do **not** certify collective envelope stability. The existing full 3D transport is unchanged.

This is a completed **transverse coasting-KV host matching solver**, separate from the input command. Finite-charge 3D/6D bunch matching, longitudinal constraints, general coupled transport and MATCH command wiring remain pending. The existing initial one-bunch RING command restrictions still apply. **Overlapping elements remain deferred and the existing isolation guard is unchanged.**

