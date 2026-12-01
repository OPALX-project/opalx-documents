### Latest integrated validation — DBA KV comparison and covariance transport

Committed and pushed as [cf5344e8b3d3](https://github.com/OPALX-project/OPALX/commit/cf5344e8b3d35edc4a90a04293c13d9cedf5c231), included in PR #699 on `694-add-named-match-command-part1`.

**Covariance correction.** Native DBA transport exposed cancellation-induced asymmetry in direct `M*Sigma*transpose(M)` evaluation in strongly correlated bend charts: approximately 1251 machine epsilons after diagonal scaling, above the unchanged 64-epsilon covariance criterion. Reuse the equilibrated Cholesky factor `Sigma=L*transpose(L)`, calculate `W=M*L` with the existing TPS/Kokkos product, and construct the symmetric Gram product `W*transpose(W)`. Input symmetry and output SPD checks remain active. A general positive/negative-shear regression checks symmetry, representable residual variance and rejection of asymmetric input. This changes host floating-point evaluation order; force equations and physical normalization are unchanged.

**Density normalization.** For an aligned long bunch with laboratory RMS length `sigma_z`, the equivalent coasting-KV RMS current is `I_KV=3*abs(Q)*beta*c/(5*sqrt(5)*sigma_z)` for the uniform spatial ellipsoid and `I_KV=abs(Q)*beta*c/(2*sqrt(pi)*sigma_z)` for GaussianRms. These are RMS-force normalizations, not central line/peak currents. Direct kick regressions cover both profiles, both charge signs and rest-frame aspect ratios 100/1000/10000. Physical bunch charge Q stays fixed within each transport pass; full midpoint widths and correlations evolve.

**Independent DBA comparison.** A new C++ fixture constructs native sector bends, drifts and a multipole quadrupole matching one cell of the six-cell, 250 MeV electron DBA. It reads no OPAL input files or external maps. Analytic hard-edge Hill maps and independently integrated scalar KV envelopes/particle maps supply the reference. Production DOP853 reference rays (DT=12.5 ps), actual FD/Richardson external half-maps and `transportSpaceCharge` supply the comparison. NS gives 5*NS kicks and 10*NS external half-maps in this cell.

At initial equivalent KV current 1000 A and laboratory `sigma_z=0.1 m`:

| NS | Horizontal phase equivalent | Vertical phase equivalent | Scaled transverse covariance discrepancy from KV |
|---:|---:|---:|---:|
| 1 | 0.663047106 | 1.651391856 | 3.58691e-3 |
| 2 | 0.663607278 | 1.651269091 | 8.72741e-4 |
| 4 | 0.663746351 | 1.651238516 | 2.08379e-4 |
| 8 | 0.663781050 | 1.651230883 | 5.53426e-5 |
| 16 | 0.663789721 | 1.651228975 | 4.00994e-5 |
| Coasting KV reference | 0.663792006 | 1.651228326 | — |

The phase equivalents are `6*acos(trace(M_i)/2)/(2*pi)` from the two transverse blocks of a **single cell**. They recover the full-ring tunes in the periodic coasting limit. For the finite 3D bunch they are comparison diagnostics, not full 6D normal-mode tunes or a six-cell self-consistent tracking result. The high electron current is a formal numerical test parameter.

- Successive NS covariance changes, with fixed reference scaling, are `2.71492e-3`, `6.67268e-4`, `1.66219e-4`, `4.15217e-5`; refinement ratios **4.06871, 4.01439, 4.00319**, corresponding to observed orders **2.02457, 2.00518, 2.00115**. Transverse phases also show factor-four self-refinement. This validates second-order Strang transport with actual external halves and midpoint density.
- The zero-charge comparison includes analytically known sector dispersion from the nonzero `sigma_delta=1e-8` SPD embedding. Its scaled covariance discrepancy is **9.42e-10**.
- Finite-bunch differences are separate from NS error. At NS=64 and initial laboratory lengths 0.05/0.10/0.20 m, increasing Q proportionally to keep initial equivalent current fixed gives covariance discrepancies **1.55593e-4 / 4.31553e-5 / 1.19052e-5**. Longitudinal fields/evolution/correlations, small momentum spread and numerical errors remain in this comparison; increasing NS alone does not remove the 3D-to-coasting model gap. Splitting and model errors can partly cancel.

**Validation:**

- **193/193 CTest targets passed**, including **17 two-rank MPI targets**, in **75.26 s**. No CTest target was skipped. Five existing conditional GTest cases skipped: the optional machine-map benchmark, unsupported FFT decomposition, two pair-load-balancing configurations and P3M parallel-only coverage. No new regression skipped.
- Three new DBA GTest cases and the general covariance-shear regression pass on one and two ranks. Full 6D covariance, composed 6D Jacobian and transverse phase estimates agree bitwise across ranks in the DBA test.
- Existing launcher/settings: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`. No new launch pattern or timeout change.
- Full Release/OpenMP build with Clang 21.1.8, focused TPS/optics Doxygen, clang-format dry-run/Werror and diff checks passed. **Zero compiler/Doxygen warnings.** Committed source hashes match the successful full-suite snapshot; original DBA inputs/maps are unchanged. CPU/OpenMP validated locally; no local CUDA/HIP hardware validation claimed.

This completes the DBA coasting-limit kick/NS regression comparison and the general covariance transport correction. A finite-current periodic 6D covariance solver, longitudinal constraint and MATCH command wiring remain pending. The initial one-bunch static magnetic RING restrictions remain in force. **Overlapping elements remain explicitly deferred; the overlap guard is unchanged.**

Local reproducible evidence: `~/git/opalx-documents/prs/693/match-694/dba-kv-tps-comparison/` (report, CTest/JUnit logs, source hashes, comparison tables, figure and complete diff).

