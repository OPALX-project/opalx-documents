# NS-controlled Strang transport — validation and publication

Status: implemented and validated in `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`, base `72eabc58fac372fa3fb976963df39c31989361dc`. **All 12 source/build/test files committed and pushed** as `d9762b332c8d4d921dfd70c2737fcca2863ef0ed`. Remote head verified; working tree clean. Issue #694 updated and read back, remains OPEN.

## Meaning and implementation

For each retained isolated body or ownerless drift interval of length L, NS defines h=L/NS. Each slice uses actual entrance-to-midpoint and midpoint-to-exit external maps, with a full integrated SC kick h in the middle. Thus NS=1 means one kick/two external halves; NS=2 means two kicks/four halves. Clipped bodies/recurrences are treated as distinct retained reference intervals. NS is independent of external DT, FD amplitudes/Richardson levels and tensor quadrature.

Midpoint density is obtained by transporting the full canonical covariance through the first external half, then converting its spatial block into the rest frame and evaluating the chosen analytic RMS tensor. Positions are fixed during the kick, so density is constant during that kick. Later kicks recompute density from the evolving full covariance; longitudinal widths are not frozen.

New `Algorithms/SpaceChargeTransport.h/.cpp` supplies an immutable value-owned external plan and a single-pass covariance propagator:

- Interior path stations use actual external reference integration, tracked path bisection and transported frames. Both external halves independently reuse the existing FD/Richardson ray builder; no matrix square roots or interpolated states. Source endpoints/joins remain exact copies of the original pass.
- Actual localized path and Kahan low parts are retained. SC lengths use compensated endpoint differences; total length is accumulated with compensation.
- A plan caches external half-maps/frames/fields. Every propagation computes fresh midpoint density and kicks, retaining per-slice covariance/tensor diagnostics.
- Explicit canonical chart bridges compose `M_right * K * M_left`; the returned polynomial is frozen along THIS covariance trajectory, not the Jacobian of the nonlinear covariance update or a universal map for other distributions.
- Reusable centered covariance transport rejects nonlinear/order-zero/affine maps and validates numerical SPD through equilibrated Cholesky.
- New isolated-field policy rejects observed nominal/support overlaps and RF at reference/shadow field evaluations. Legacy tracker/builder calls retain default field summation; existing field-evaluation arithmetic and stepping tolerances are preserved.
- Plan-size limits, positive NS/DT, source availability/contiguity/method, provenance and path resolution are validated. No element maps are attached or published by this API.

## Validation

- **184/184 CTest entries PASS**, including **14 multi-rank entries**, **69.83 s**. Existing configured launcher: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`.
- **10 new GTest cases PASS on both one and two ranks**, including explicit MPI agreement of the full covariance and composed Jacobian.
- Full Release/OpenMP build with Clang 21.1.8: PASS, zero compiler warnings.
- Focused TPS/optics Doxygen: PASS, zero warnings. Formatting dry-run/Werror and git diff --check: PASS.
- Existing OrbitThreader suite passed, including reference/shadow integration and membership-reuse arithmetic regressions. All previous MATCH/MOMENTS, analytic tensor and coordinate/kick suites are included.
- SHA-256 snapshot of all 12 source/build/test files remained unchanged during the full suite.

C++ fixtures only; no OPAL input files are executed. Coverage includes NS=1/2/4/8/64 path stations and exact-once coverage; independently calculated external halves in a varying conservative quadrupole field; evolving/recomputed midpoint density and reuse with different covariances; zero current, canonical form and global-order restoration; ownerless drifts/body transitions; recorded and newly sampled overlaps/RF; invalid inputs/nonlinear/affine covariance transport; and independent RMS moment-ODE convergence for both profiles.

## Numerical convergence

The independent reference integrates `dSigma/ds=A(Sigma,s)*Sigma+Sigma*transpose(A(Sigma,s))` using scalar dense arithmetic and fine RK4, sharing only the separately validated analytic field tensor. It calls no production TPS maps, kicks, covariance products or split schedule. Reference refinement 1024→2048 steps changes the scaled covariance by less than 1e-10. Reported error is the Frobenius norm of `(Sigma_NS-Sigma_RK4)_ij/sqrt(Sigma_initial_ii*Sigma_initial_jj)`.

Drift plus self-consistent space charge:

| NS | Uniform ellipsoid | Gaussian RMS |
|---:|---:|---:|
| 1 | 6.07887879e-06 | 6.63809167e-06 |
| 2 | 1.51949755e-06 | 1.65927092e-06 |
| 4 | 3.79861151e-07 | 4.14802633e-07 |
| 8 | 9.49633307e-08 | 1.03698576e-07 |

Varying conservative external quadrupole plus self-consistent space charge:

| NS | Uniform ellipsoid | Gaussian RMS |
|---:|---:|---:|
| 1 | 7.32372621e-06 | 7.93531992e-06 |
| 2 | 1.83058319e-06 | 1.98344244e-06 |
| 4 | 4.57624484e-07 | 4.95836855e-07 |
| 8 | 1.14403831e-07 | 1.23956759e-07 |

Observed log2 refinement orders over all four model/field combinations: **2.00002858–2.00028186**, consistent with second-order Strang transport. Full data are in `convergence.json` and verbose focused test logs.

## Failures investigated and numerical budgets

The first focused run exposed cumulative path-station discrepancies (~1.3e-13 m by NS=8) caused by relabelling each localized actual path as its exact requested target. Removed that relabelling; subsequent station searches start from the actual integrated path, preventing accumulation. A 64-slice regression exercises this directly.

After that correction, the initial nominal-station test margin 2e-15 m was below the inherited localization floor. The test now derives its bound from `2*max(1e-12*DT*c,64*epsilon*1m)` for these sub-metre fixtures, with twice that for a difference of independently localized endpoints. No production tracker/localization tolerance changed. Actual drift positions are also checked against their retained physical path values.

Other new budgets: external drift Jacobians 2e-10 scaled; independently built varying-field halves versus a full map 2e-8; covariance/composed-map agreement 2e-11; independent RK4 refinement <1e-10 and expected error ratios 3.7–4.3. Strict Doxygen initially rejected partially documented parameters; documentation was completed, not warnings suppressed.

## Scope and limits

**Overlapping elements remain deferred and are rejected when observed.** Geometric overlap detection remains sampled, with the existing ray tracker resolution limits; it is not a proof about unresolved holes/grazing features. Plans are snapshots and must be rebuilt after lattice/species/reference edits. The source pass and new plan must use consistent reference data/integration method; source reference/closure error is not repaired by NS refinement.

This implements the host NS transport engine. A periodic covariance solve, longitudinal constraints/stable 6D modes, MATCH command model/NS attributes and an analytic particle field-provider adapter remain separate work. No new particle pusher or GPU evaluation was introduced. CPU/OpenMP was validated; GPU hardware was not exercised. The closed RMS model omits nonlinear filamentation/halo; quadrature and map/reference/model errors remain independent of splitting error.
