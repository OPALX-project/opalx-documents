# Transverse fixed-current KV matching — outer iteration

Implemented in `/Users/adelmann/git/opalx-match` on `694-add-named-match-command-part1`, based on `cf5344e8b3d35edc4a90a04293c13d9cedf5c231`. **Committed and pushed** as [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9). Remote branch and PR #699 head verified; OPALX working tree clean. [Issue #694](https://github.com/OPALX-project/OPALX/issues/694) implementation status and test results were updated and read back. Overlapping elements remain deferred.

The new host solver reuses the existing linear covariance calculation inside a damped density iteration. It finds a self-consistent transverse coasting-KV covariance for the native DBA cell at fixed current. The final solution passes an independently recomputed transport check. A finite-current 6D bunch equilibrium and MATCH command integration remain separate work. Overlapping elements remain deferred.

## Implementation

`Algorithms/TransverseKvMatcher.h/.cpp` supplies an immutable host snapshot built from the existing `SpaceChargeTransportPlan`. It reuses that plan's actual finite-difference external half-maps and physical slice lengths. No external rays are retraced during the density iteration.

The initial supported model is uncoupled transverse coasting KV in static external fields, with fixed reference energy, aligned sections and zero normal magnetic field. The caller explicitly declares equivalent local entrance/exit coordinates. For the six-cell DBA, one symmetry cell is a valid period. The solver does not infer orbit closure or lattice symmetry from a matrix.

It extracts the fixed-delta, fixed-arrival transverse block of each external **section-slope** draft and converts its momenta to p/(mc). Extracting the upper-left block of the full common-time canonical 6D map would impose a different longitudinal gauge constraint and is deliberately avoided.

The class rejects resolved x/y coupling, normal magnetic field, tilted reference sections, nonconstant reference momentum and resolved first-order arrival dependence. The caller supplies a static lattice; a reference Jacobian cannot certify absence of time-dependent focusing gradients. Plans are value snapshots and must be rebuilt after lattice/species/reference edits.

`MatchedCovariance::computeCanonical()` exposes the existing linear covariance calculation for a supplied periodic canonical 4D matrix. The COF entry point retains its existing mechanical/canonical conversion, energy-drift validation, spectrum, normalization, positivity and periodicity checks. A regression compares the two entries on a coupled canonical example and obtains identical covariance, phases and residuals. The linear solver was reused, not replaced.

The new source/header are registered and installed through the existing Algorithms CMake file. The new public mathematics and scope are included in focused Doxygen. No MATCH attributes, distribution interfaces or particle/device algorithms changed.

## Fixed-current transport and outer solve

For current magnitude I [A], reference U=beta*gamma, and species rest energy massEV [eV],

\[
I_A=\frac{4\pi\epsilon_0\,\mathrm{massEV}\,c}{|\mathrm{chargeE}|},\qquad
K=\frac{2I}{I_AU^3}.
\]

At each actual external midpoint, take RMS widths X and Y from the transported covariance and apply the canonical TPS shear

\[
S_x=\frac{K}{2X(X+Y)},\qquad S_y=\frac{K}{2Y(X+Y)},\qquad
\pi_x^+=\pi_x^-+hUS_xx,\quad \pi_y^+=\pi_y^-+hUS_yy.
\]

Current stays fixed. This is a direct coasting model: it needs no finite-bunch length, total-charge conversion or longitudinal reset. The existing full 3D uniform-ellipsoid/Gaussian transport remains unchanged. Per-plane covariance propagation uses symmetric Cholesky/Gram products, consistent with the preceding covariance correction.

The iteration starts from the zero-current linear match, or an optional uncoupled SPD shape seed rescaled to the prescribed x/y normalized RMS emittances. Each iteration transports the current density, constructs its frozen period map, and calls the existing linear solver to obtain a new matched covariance for that map.

Updates interpolate Twiss beta and alpha rather than blending covariance matrices directly. With prescribed normalized RMS emittance epsilon,

\[
\beta_{n+1}=(1-\lambda)\beta_n+\lambda\beta_{\rm linear},\qquad
\alpha_{n+1}=(1-\lambda)\alpha_n+\lambda\alpha_{\rm linear},
\]

\[
\Sigma_{n+1}=\epsilon
\begin{pmatrix}
\beta_{n+1}&-\alpha_{n+1}\\
-\alpha_{n+1}&(1+\alpha_{n+1}^2)/\beta_{n+1}
\end{pmatrix}.
\]

This preserves positive definiteness and the prescribed plane emittance in exact arithmetic. The solver assigns emittances by x/y plane even when the positive-imaginary eigenphase ordering reverses.

For D=diag(sqrt(Sigma_ii)), define

\[
r(A,\Sigma)=\frac12\|D^{-1}(A-\Sigma)D^{-1}\|_F.
\]

Both the transported-covariance residual and the frozen-linear-update residual must pass. The solver then recomputes a fresh transport and inner match before returning a solution. Defaults are damping 0.5, at most 128 iterations, and residual ceilings 1e-8. Existing linear matching tolerances are unchanged.

The result exposes iteration history, evaluation count and explicit `Converged`, `IterationLimit` or `RejectedMap` status. Only a verified converged result contains a solution. Limits/rejections do not establish nonexistence of a physical match. Fixed damping need not converge for every current or lattice; optional seeds permit caller-controlled continuation.

## DBA results

The fixture uses native sector bends, drifts and a multipole quadrupole for the existing 250 MeV electron DBA. Normalized RMS x/y emittances are 2e-6 and 7e-6 m, without pi. Reference and external half-maps retain DOP853 at DT=12.5 ps and one finite-difference Richardson level. No input files or field maps are read by the tests.

The independent reference uses analytic hard-edge optics and scalar KV envelope/particle-map equations integrated by RK4. It does not call the new matcher or a production field tensor/covariance transporter. Stored reference widths at 100 and 1000 A are independently checked for periodicity by integration.

At 1000 A, the independent coasting reference has Qx=0.6637920064425 and Qy=1.6512283260938. The six-cell tune values below are six times the positive cell phase, appropriate to this verified DBA symmetry and branch. The covariance discrepancy uses the same diagonally scaled Frobenius norm divided by two as defined above, with the independent reference as the scale.

| NS | Outer iterations | Fresh periodic residual | Covariance discrepancy from KV | Qx | Qy |
|---:|---:|---:|---:|---:|---:|
| 2 | 23 | 9.58418e-9 | 3.04377e-4 | 0.663628164 | 1.651270819 |
| 4 | 23 | 9.57116e-9 | 7.59636e-5 | 0.663751105 | 1.651238939 |
| 8 | 23 | 9.56785e-9 | 1.89817e-5 | 0.663781785 | 1.651230979 |
| 16 | 23 | 9.56751e-9 | 4.74344e-6 | 0.663789451 | 1.651228989 |
| 32 | 23 | 9.56875e-9 | 1.18435e-6 | 0.663791367 | 1.651228492 |

Covariance refinement ratios are **4.00688, 4.00195, 4.00166, 4.00511**; observed orders are **2.00060–2.00248**. At NS=32, full-ring tune differences from the independent coasting reference are **6.39e-7 horizontally** and **1.66e-7 vertically**. The frozen-map update residual is 5.94e-9. Remaining differences in this scan are dominated by NS discretization, not the outer iteration.

At 100 A and NS=16, convergence takes 22 iterations with periodic residual **6.13e-9**. Qx=0.7590575656550 and Qy=1.6855701037248, versus independent 0.7590578186134 and 1.6855700324740. Zero-current recovery also passes and performs a separate final verification pass.

The high electron currents are formal numerical test parameters. All these results concern transverse coasting matching, not a finite-bunch longitudinal equilibrium.

![Self-consistent DBA KV matching convergence](transverse-kv-matching.png)

Each point is a converged outer solve at fixed 1000 A and prescribed normalized emittances. The top panel compares its covariance with the independent continuous KV reference; the dashed curve is proportional to NS^-2. The bottom panel shows absolute tune differences. Outer iteration and NS refinement are separate convergence requirements.

## Regression coverage and validation

Eight new regression cases are exercised on one and two MPI ranks through the existing `TestDbaKvSpaceCharge` and `TestMatchedCovariance` registrations:

- Reference-free canonical entry agrees with the existing linear covariance calculation.
- Zero-current recovery, fixed-current periodicity, independent KV covariance/tunes and second-order NS refinement.
- Different SPD shape seeds and damping 1.0/0.25 converge to the same solution; prescribed plane actions are checked to relative 1e-10.
- Reversed local axes retain physical plane actions despite reversed eigenphase order.
- Ambient TPS order 0/1/4/EXACT is preserved.
- Invalid current, emittances, covariance, coupling and iteration settings are rejected; iteration limit and rejected linear maps publish no solution.
- A 100 A reference checks current dependence independently of the 1000 A case.
- Resolved skew coupling is rejected, and a duplicate native bend still triggers the existing deferred-overlap guard.

The MPI test compares complete covariance/Jacobian entries, phases, final residual and iteration count with exact cross-rank equality. The initial model supports uncoupled x/y motion; a coupled covariance or skew external map is rejected rather than silently projected to that model.

**Full validation: 193/193 CTest targets passed**, including **17 two-rank MPI targets**, in **75.02 s**. No CTest target skipped. Seven existing conditional GTest cases skipped: optional machine-map benchmark, two single-rank aggressive-sync cases, FFT decomposition, two pair-load-balancing configurations and P3M parallel-only coverage. None of the new regressions skipped. Case counts are taken from the complete `LastTest.log`; successful JUnit stdout is truncated at 1024 bytes and is not sufficient for counting all internal case skips.

Full Release/OpenMP build with Clang 21.1.8, focused Doxygen, clang-format dry-run/Werror and diff checks passed. Compiler and Doxygen warning counts are zero. SHA-256 checks verify all eight changed source/build/test files remained unchanged during the full suite. Original DBA inputs are unchanged. CPU/OpenMP and MPI were exercised; no local CUDA/HIP hardware run is claimed.

New outer residual ceilings are defined above and are separate from existing MATCH acceptance. Regression bounds include covariance agreement below 2e-5 and tune agreement within 3e-6 at NS=32, with refinement-ratio checks 3.5–4.5; the actual errors are substantially smaller. The 100 A check uses covariance bound 3e-6 and tune bound 5e-7. No existing acceptance threshold, field model, FD setting, tracker tolerance or test timeout was changed.

## Scope and reproduction

A converged result establishes numerical self-consistency and stable supported **frozen particle modes**. It does not certify collective envelope stability. A periodic KV envelope can be collectively unstable; that analysis remains distinct. Static-lattice validity and physical identification of equivalent sections remain caller responsibilities. General coupled transverse motion, finite-charge 3D bunch matching, longitudinal constraints and MATCH command wiring are outside this first implementation. **Overlapping elements remain deferred.**

From `/Users/adelmann/git/opalx-match`:

```sh
cmake -S . -B build_openmp
cmake --build build_openmp -j 6
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8
cmake --build build_openmp --target tps_docs
```

For detailed solver output, add `-R '^Test(DbaKvSpaceCharge|MatchedCovariance)(MPI)?$' -V` to CTest. In this report directory, `node collect_results.mjs` verifies source hashes and regenerates tables from the retained complete full-suite log; `/opt/homebrew/bin/gnuplot plot_convergence.gp` regenerates PNG/PDF figures. Evidence includes `review.patch`, `result.json`, source hashes, CTest inventory/JUnit/full output, focused logs, CSV and figures. No Python was used.
