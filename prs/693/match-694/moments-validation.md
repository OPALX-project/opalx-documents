# MOMENTS integration validation — 26 November 2026

Committed and pushed from `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`, as `32663868ebd99e3bae8944b18e4f6acdcaea5f28; TPS integration merge `8d3e13440dec9840ce1be0b22e9904e8fbd2417b` is included. Latest integrated validation:179/179CTest entries pass including12multi-rank,74.30s; see tps-review-integration/RESULTS.md. Earlier pre-merge studies and their logs are retained below.

## Contract

`TYPE=MULTIVARIATEGAUSS, NPARTDIST=256, MOMENTS=matched, SIGMAZ=..., SIGMAPZ=...` consumes a successful named MATCH. The distribution can be defined before MATCH. It retains the two positive explicit longitudinal population RMS widths and overwrites all transverse sigmas and all supplied correlation inputs. A common-time/section tangent transformation includes local frame, arrival-time and magnetic-force terms. The shared Distribution is not mutated with a resolved target.

Three-sigma latent-normal variance is compensated only for this opt-in population covariance path. Existing ordinary sampling retains its cutoff convention. Finite sample moments fluctuate; tail densities remain bounded rather than exactly Gaussian.

Initial scope: one fresh beam, source and bunch in a static magnetic RING; one RUN per MOMENTS TRACK, no emission/delays/offsets/images, restart, populated-bunch reuse, decay/global processes or SPECTRALTUNES. The launch reference is inherited from MATCH; an explicit INITIALORBIT must use the same COF execution. Historical snapshots do not detect every lattice edit; recompute COF/MATCH after editing elements.

## Build, unit and native checks

- Release/OpenMP, Clang 21.1.8, normal build_openmp toolchain. Project-default IPPL master resolved to 78651d0 in this checkout; no dependency source changes.
- All 178 CTest entries pass, including single-rank and two-rank numerical/sampler tests; final run 89.17 s. No OPAL input files are executed by C++ unit tests.
- Regression coverage: forward MOMENTS name parsing, correlation override, count/width/emission validation, source restrictions, tilted section and magnetic-flow covariance conversion, population cutoff correction, and preservation of the ordinary three-sigma convention. Statistical covariance checks use N=400000 and tolerance 0.015*sigma_i*sigma_j: at least six Gaussian standard errors, below the 2.6663% uncompensated variance bias.
- Nine native rejection cases pass: delayed source, source offset, two sources, wrong INITIALORBIT execution, conflicting TRACK time, nonzero ZSTART, SPECTRALTUNES, missing MATCH and a second RUN. These are standalone DBA studies, outside unit_tests.
- Doxygen succeeds with zero warnings; manual validator passes 58 chapters and both edited HTML chapters render. git diff --check and final diff review pass. ASan was not run. CPU/OpenMP validated; CUDA/HIP not checked locally.

Final test log: [moments-final-unit-tests.log](moments-final-unit-tests.log). Native restriction cases: `/Users/adelmann/git/dba-lattice/dba-match-1/moments-restrictions/results.csv`.

## Statistical covariance convergence

Native MOMENTS sampling is followed by **one TPS turn**, six independent seeds at each size. This separates sampling convergence from nonlinear element-transport bias. Define LL^T=Sigma_target and e_d=||L^-1 (Sigma_sample-Sigma_target) L^-T||_F/sqrt(d), with d=4 for transverse and d=2 for the initial longitudinal block. Values below are RMS errors across six seeds.

| N | Transverse after TPS turn | Initial longitudinal block |
|---:|---:|---:|
| 256 | 13.2720% | 10.5623% |
| 1,024 | 6.6857% | 6.8694% |
| 4,096 | 3.4030% | 2.0451% |
| 16,384 | 1.7596% | 1.6152% |
| 65,536 | 0.8231% | 0.5844% |
| 262,144 | 0.4230% | 0.2487% |

Transverse log-log slope is -0.4982 (expected Monte Carlo rate -0.5). There is no observed 2.6663% truncation-bias floor. Initial and one-turn transverse errors coincide because the matched normalized TPS map is orthogonal; this equality is expected and is not independent validation of native tracking.

![Statistical moment convergence](/Users/adelmann/git/dba-lattice/dba-match-1/moments-convergence/moments-convergence.png)

![One TPS turn, 262144 particles](/Users/adelmann/git/dba-lattice/dba-match-1/moments-convergence/one-turn-histograms.png)

## Native one-turn element tracking

Two independent 256-particle ensembles were tracked for a full directed turn with the standard all-particle boundary refinement and DT=2.5e-11 s. Counts (256), IDs and total macroparticle charge (-1e-15 C) are preserved. In the above target-whitened L2 metric, native-minus-same-sample-TPS covariance is **0.00872% on one rank** and **0.01348% on two ranks**. The native final errors against the target are 11.285% and 9.754%, respectively: finite-N fluctuations, not the much smaller transport discrepancy. Rank-dependent seeds give different ensembles; equality of particle lists between rank counts is not expected.

![Native one-turn histograms, 256 particles](/Users/adelmann/git/dba-lattice/dba-match-1/moments-track-256/native-one-turn-histograms.png)

The transverse panels are projected onto the fixed field-free COF section. Longitudinal panels use orbit-local common-time coordinates. A first short field-free step provides the launch snapshot because the tracker does not dump initial particles. Identical seed and single-thread runs allow same-ID pairing. The section projection and frame reconstruction assumptions are checked in track_matched.py; uninitialized H5 TaitBryant angles are not used.

**Longitudinal evolution is not matched:** sigma_z grows from 1.04 nm to 0.284 mm on one rank (1.08 nm to 0.299 mm on two ranks). Dispersion/time of flight matters. The current MATCH establishes no periodic longitudinal or 6D equilibrium.

A previous 1024-particle native study exceeded its 600 s limit under ordinary boundary refinement. It is recorded as incomplete, not as a numerical pass. Large-N convergence above uses TPS; it does not claim a 262144-particle native element-tracking result. No experimental boundary subsampling was enabled.

## Reproduce

Use `/Users/adelmann/.venv-h6/bin/python` and scripts in `/Users/adelmann/git/dba-lattice/dba-match-1`:

- `track_matched.py --moments --particles 256 --dt 2.5e-11 --ranks 1 --output <new-path>`; repeat with ranks 2.
- `moments_convergence.py` reuses completed case directories, generating CSV, fit JSON, PNG and PDF. Remove or move only task-owned results deliberately before regenerating native cases.
- `plot_moments_tracking.py` regenerates native histograms and the summary CSV.
- `check_moments_restrictions.py` checks the nine native failures using the existing configured CTest MPI launcher.
- `verify_gaussian_closure.py` independently checks the proposed Gaussian RMS/core normalization in spherical dimensionless units; direct radial averaging and the convolution formula agree to ~1e-17. This is a design calculation, not production SC.

## Next discussion

See [space-charge-design.md](space-charge-design.md): shared analytic field physics, uniform ellipsoid versus classical KV, Gaussian RMS closure versus core gradient, 6D chart and equilibrium requirements, unique path slicing/NS semantics with overlaps, and staged tests. No SC implementation or NS parser attribute has been added.
