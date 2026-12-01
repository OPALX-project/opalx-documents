# DBA KV reference versus TPS space-charge transport

Implemented and validated in `/Users/adelmann/git/opalx-match`, based on `e7d1fe5d452c5335e8b514a463ac9b6beb00acc8`. **Committed and pushed** as [cf5344e8b3d3](https://github.com/OPALX-project/OPALX/commit/cf5344e8b3d35edc4a90a04293c13d9cedf5c231). Remote branch and PR #699 head verified; working tree clean. [Issue #694](https://github.com/OPALX-project/OPALX/issues/694) updated and read back; overlapping elements remain deferred.

The production TPS kicks have the expected KV RMS normalization. Actual finite-difference external half-maps and midpoint-density kicks give second-order NS convergence through a native DBA cell. The comparison also exposed a covariance cancellation defect, now fixed without relaxing acceptance checks.

## Comparison and conventions

The C++ fixture constructs a sector bend, drift, quadrupole, drift and second sector bend. It uses the same lengths, curvatures, signed focusing, 250 MeV electron momentum and normalized RMS emittances as the existing DBA input. It reads no OPAL input files or external maps. One of the six identical cells is sufficient for the periodic coasting-KV reference.

The independent oracle integrates scalar KV envelope and particle-map equations with RK4. It does not call a production field tensor, TPS map, covariance transporter or Strang scheduler. It checks analytic zero-current optics, the known 1000 A periodic solution, and refinement from 5 mm to 2.5 mm steps.

Production reference rays use DOP853 at DT = 12.5 ps. Both external halves use the existing centered finite-difference construction with one Richardson level. These settings, the field model and tracker tolerances are unchanged. NS is the number of slices per retained body; this five-body cell therefore contains 5*NS kicks and 10*NS actual external half-maps. Overlapping elements remain deferred.

The comparison is made in fixed-section slopes `(x,x',y,y',zeta,delta)`. Production transport evolves the full common-time canonical 6D covariance, with explicit chart conversions at entry and exit. The six-dimensional embedding has laboratory RMS length 0.1 m and RMS relative momentum spread 1e-8. The latter is nonzero to keep the covariance positive definite.

The reported Q values are **six-cell equivalents of the two transverse block phase advances**, obtained as 6*acos(trace(M_i)/2)/(2*pi). In the periodic coasting limit these are the reference full-ring tunes. For a finite bunch with longitudinal coupling they are comparison diagnostics, not a full 6D normal-mode analysis or a six-cell self-consistent tracking result. No finite-current periodic MATCH solver was added.

## Density normalization

For an aligned long bunch, the existing 3D tensor has transverse depolarization factor Nx -> Y/(X+Y). Combining its profile coefficient with the relativistic kick gives an RMS-equivalent coasting current

\[
I_{\rm KV}=\frac{|Q|\beta c}{\sigma_z}
\begin{cases}
3/(5\sqrt5), & \text{uniform spatial ellipsoid},\\
1/(2\sqrt\pi), & \text{Gaussian RMS closure}.
\end{cases}
\]

Here Q is signed physical bunch charge in coulombs and sigma_z is the laboratory RMS length in metres. These are RMS-force normalizations, not centre line or Gaussian peak currents. The independent KV oracle uses K = 2*I_KV/(I_A*beta^3*gamma^3), with I_A = 17045.0902311 A for electrons.

The native transport comparison uses a uniform ellipsoid and initial I_KV = 1000 A. Q is held fixed throughout each pass. Every kick recomputes the full 3D midpoint density; neither widths nor correlations are reset to the KV reference. The high current is a formal test parameter for this relativistic electron lattice.

Direct kick regressions cover both profiles, both charge signs and rest-frame longitudinal/transverse aspect ratios 100, 1000 and 10000. They compare against the independent cylindrical force coefficients Sx = K/[2*X*(X+Y)] and Sy = K/[2*Y*(X+Y)]. Finite-length corrections are bounded using log(aspect)/aspect^2. The 3D tensor formulas themselves were not changed.

## NS convergence

The coasting-KV reference at 1000 A is Qx = 0.6637920064425, Qy = 1.6512283260938. The covariance discrepancy E below is the transverse Frobenius norm, with each entry divided by sqrt(Sigma_ref,ii*Sigma_ref,jj).

| NS | Qx | Qy | E against coasting KV |
|---:|---:|---:|---:|
| 1 | 0.663047106 | 1.651391856 | 3.58691e-3 |
| 2 | 0.663607278 | 1.651269091 | 8.72741e-4 |
| 4 | 0.663746351 | 1.651238516 | 2.08379e-4 |
| 8 | 0.663781050 | 1.651230883 | 5.53426e-5 |
| 16 | 0.663789721 | 1.651228975 | 4.00994e-5 |

At NS=16, the absolute tune differences are 2.286e-6 horizontally and 6.487e-7 vertically.

To isolate discretization from the finite-bunch model gap, compare successive covariances using the same fixed reference scaling:

| Pair | Covariance change | Ratio to next change | Observed order |
|---|---:|---:|---:|
| NS 1 -> 2 | 2.71492e-3 | 4.06871 | 2.02457 |
| NS 2 -> 4 | 6.67268e-4 | 4.01439 | 2.00518 |
| NS 4 -> 8 | 1.66219e-4 | 4.00319 | 2.00115 |
| NS 8 -> 16 | 4.15217e-5 | — | — |

Both transverse block phases also exhibit factor-four self-refinement. The expected second-order Strang behavior is recovered using actual half-maps and transported midpoint density.

![TPS DBA convergence](dba-kv-tps-convergence.png)

The top panel compares transverse block tune estimates with the coasting-KV reference at fixed initial equivalent current. The bottom panel isolates NS discretization by comparing successive transverse covariances. The dashed curve is proportional to NS^-2; it is a guide to convergence, not an extrapolated 3D equilibrium.

## Finite-bunch difference

At NS=64, increase laboratory bunch length and increase |Q| proportionally so that the initial RMS-equivalent current stays at 1000 A:

| sigma_z [m] | Covariance discrepancy from coasting KV |
|---:|---:|
| 0.05 | 1.55593e-4 |
| 0.10 | 4.31553e-5 |
| 0.20 | 1.19052e-5 |

This decreasing discrepancy is consistent with approach to the coasting limit. The full 3D model retains longitudinal fields, changing length and spatial correlations, and the embedding retains a small momentum spread. Those effects, external-map error and roundoff remain in the comparison. Increasing NS alone does not remove them. Splitting and model errors can partly cancel, so the norm against the coasting reference need not decrease monotonically all the way to its limit.

At zero charge, analytic sector dispersion must be included in the expected covariance because the SPD embedding has nonzero delta width. With that contribution included, native half-map transport agrees within 9.42e-10 in the same scaled norm. This separates the numerical baseline from the finite-bunch space-charge difference.

## Covariance defect and correction

The first native DBA test failed in covariance validation. Direct evaluation of M*Sigma*M^T along two dense multiplication paths introduced a scaled asymmetry of approximately 1251 machine epsilons in a correlated bend chart, exceeding the unchanged 64-epsilon input symmetry budget. This was numerical cancellation, not an invalid input density.

`SpaceChargeMap.cpp` now reuses the equilibrated Cholesky factor Sigma=L*L^T already computed during validation, forms M*L with the existing TPS/Kokkos matrix product, and constructs the symmetric Gram product (M*L)*(M*L)^T. Each symmetric pair is evaluated once. Input symmetry and output positive-definiteness checks remain in place.

This is a general covariance-transport correction, not a DBA branch or special tolerance. A separate regression undoes several strong positive/negative shears, verifies exact output symmetry and the representable residual variance, and still rejects asymmetric input. Existing canonical-invariant, reversibility, chart-conversion and MPI regressions pass.

The change alters host floating-point evaluation order. It introduces no new MPI collective or device kernel and changes neither force normalization nor physical transport equations. It cannot reconstruct emittances already lost when an ill-conditioned covariance was stored in double precision.

## Validation

- **193/193 CTest targets passed**, with no CTest target skipped, including **17 two-rank MPI targets**. Five existing conditional GTest cases skipped (optional machine-map, FFT decomposition, two pair-load-balancing configurations and P3M parallel coverage); no new regression skipped. Full-suite elapsed time: **75.26 s**.
- Three new DBA test cases and the general correlated-covariance regression pass on one and two ranks. Full 6D exit covariance, composed map Jacobian and transverse phase estimates are bitwise identical across ranks in the DBA test.
- Full Release/OpenMP build with Homebrew Clang 21.1.8 passed with zero compiler warnings.
- Focused TPS/optics Doxygen passed with zero warnings. Clang-format dry-run/Werror and `git diff --check` passed.
- SHA-256 checks confirm all five source/build/test files were unchanged during the full suite.

All tests use the existing CMake/CTest MPI launcher. No timeout, tracker acceptance tolerance, finite-difference setting, original DBA input or field map was changed. CPU/OpenMP was exercised; CUDA and HIP hardware were not tested locally.

New numerical regression budgets are explicit: native external matrices/dispersion 2e-8 absolute; zero-charge covariance error below 1e-7; NS=16 coasting comparison below 5e-5 in covariance norm and 3e-6 in phase estimates; covariance self-refinement ratios 3.5–4.5 and tune ratios 3.9–4.1. The direct coasting-comparison bounds include the measured finite-bunch gap. They are test budgets, not changes to production MATCH acceptance.

## Files and reproduction

Source changes are limited to `src/Algorithms/SpaceChargeMap.cpp`, its Doxygen header, `unit_tests/Algorithms/CMakeLists.txt`, `TestSpaceChargeMap.cpp`, and the new `TestDbaKvSpaceCharge.cpp`. No parser or public API signature changed.

From `/Users/adelmann/git/opalx-match`:

```sh
cmake -S . -B build_openmp
cmake --build build_openmp -j 6
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8
cmake --build build_openmp --target tps_docs
```

For verbose comparison output, use CTest with `-R '^Test(DbaKvSpaceCharge|SpaceChargeMap)(MPI)?$' -V`. Evidence includes the focused and full test logs, JUnit results, test inventory, source hashes, `comparison.json`, CSV tables, the figure script and PNG/PDF exports. `review.patch` contains the complete proposed source diff, including the new test file. All Markdown and analysis files are kept here, outside the source and ring input packages.
