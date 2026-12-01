# Cyclotron COF → MATCH grid-crossing fix

Implemented in `/Users/adelmann/git/opalx-match` on `694-add-named-match-command-part1`, based on `d5d49543bf8fcf392395543997d4173050b4dab3`. All changes remain **uncommitted and unpushed**.

## Cause and change

The original native OPALX input completed COF, then rejected MATCH with `MATCH requires two stable, well-conditioned oscillatory modes.` The radial eigenvalue modulus error was `1.3763207363997054e-3`, exceeding the existing `1e-8` threshold. Small eigensolver residual and energy drift did not establish an accurate derivative map. Reducing the timestep or changing the finite-difference displacement produced nonmonotonic changes in the apparent instability.

The cyclotron field map uses bilinear interpolation. Field values are continuous at internal grid edges, but derivatives need not be. Host RK4/DOP853 rays previously subdivided changes in element support while integrating across internal interpolation cells without refinement. Different nearby rays therefore accumulated different unresolved quadrature errors; finite differences amplified those errors.

The existing ray-event subdivision now also detects changes in a selected cyclotron sector's radial/angular interpolation cell, including RK stages, diagnostic midpoint and endpoint. It reuses the existing spatial/time floor and recursion limit. A shared cell-index helper preserves the exact interpolation endpoint convention. A separate `interpolation_splits` diagnostic distinguishes this work from support transitions.

No eigenvalue projection, matrix symplectification, acceptance relaxation, field modification or sector ownership redesign was introduced. Finite-difference construction, Boris stepping and the strict analytic-SC overlap guard are unchanged. The synthetic same-element tests isolate interpolation crossings from support/seam events.

## Native OPALX acceptance

These are actual executable runs, outside `unit_tests`, using the existing CTest MPI launch pattern. Original lattice, observation section, energy, scales and thresholds are retained. Normalized mode emittances are `2e-6` and `7e-6` m, without a factor of pi.

| Case | MPI ranks | DT [ps] | Position FD [m] | Maximum modulus error | Symplectic residual | Periodic residual |
|---|---:|---:|---:|---:|---:|---:|
| Original settings | 1 | 40 | 1e-5 | 4.384875e-9 | 6.201154e-9 | 8.562437e-9 |
| MPI comparison | 2 | 40 | 1e-5 | 4.384875e-9 | 6.201154e-9 | 8.562437e-9 |
| Half timestep | 1 | 20 | 1e-5 | 1.518152e-9 | 2.147003e-9 | 2.964527e-9 |
| Twice FD displacement | 1 | 40 | 2e-5 | 5.238654e-9 | 7.408634e-9 | 1.022963e-8 |

All exit successfully. The one/two-rank COF and MATCH JSON files are byte-identical. Existing limits remain `1e-8` for eigenvalue modulus and `1e-7` for MATCH symplectic/periodic residuals. The original-settings relative energy drift is `-8.680761e-15`.

Run artifacts and commands: `validate_native.py`, `after-resolution.json`, `acceptance.csv`, `after-*.log`, `after-*-cof.json`, `after-*-matched.json`. Input cases are under `/Users/adelmann/git/rings/PSI-Injector2/match-zero-current/match-fixed/`. The earlier rejection is preserved in the adjacent `cyclotron-cof-match-acceptance` report.

## Distribution generation and native tracking

Input: `/Users/adelmann/git/rings/PSI-Injector2/match-zero-current/matched-distribution/track.in`.

The input executes COF → MATCH → `MULTIVARIATEGAUSS, MOMENTS=MATCHED` → one directed turn with native Boris tracking (`DT=1e-11` s, `FIELDSOLVER TYPE=NONE`). OPALX generated **4,096 particles**, preserved all unique IDs and total charge **1e-12 C**, and completed **11,867 steps**, path **13.189717917 m**, time **1.186675058063192e-7 s**. Final moving-frame transverse RMS positions are approximately **5.52410 mm** and **3.38925 mm**.

`SIGMAZ=1e-3` m and `SIGMAPZ=1e-5` in `p/(mc)` are explicit prescribed launch widths. The target is the existing zero-current transverse 4D MATCH. Longitudinal equilibrium, radial-longitudinal matching and space-charge matching are not established by this run. The HDF5 output is at common time in the moving frame; `matched.json` uses a fixed section. Directly subtracting those covariance matrices would mix charts. No finite-sample covariance was forced to equal the target.

Output: `matched-distribution/track.h5`. Command and raw run log: `distribution-command.json`, `matched-distribution.log`.

## Regression and build validation

- Full build succeeds with Clang 21.1.8, Release/OpenMP, without compiler warnings in `full-build.log`.
- **188/188 configured CTest targets pass**, including **16 multi-rank targets**. Complete final evidence is in `all-tests-final-verbose.log` and `LastTest-final.log`.
- Five new regression cases pass on one and two ranks: cell endpoint convention; radial/angular crossings against independently refined uniform RK4; bitwise unchanged smooth-cell/Boris steps; finite-difference map-column accuracy; reverse transport and rank agreement. No input decks are run inside unit tests.
- Seven existing conditional GTest cases skip: the opt-in machine-map benchmark, two aggressive-sync cases requiring multiple ranks, the FFT decomposition case, two pair-load-balancing cases, and the P3M parallel-only case. Their exact names are recorded in `result.json`. No new regression case skips.
- TPS Doxygen succeeds with an empty warning log. Formatting and `git diff --check` pass. Public ray documentation explains the numerical change.
- Source checksums are in `tested-source-sha256.json`; `collect_validation.py` reproducibly checks cached inventory, preserved logs, rank-identical outputs, particles and charge.

## Remaining limits

Resolving grid crossings adds host integration work. These COF+MATCH checks take about **20–23 s** locally; this is an accuracy fix, without a performance optimization claim. The original FD settings pass, but arbitrary smaller finite differences can still amplify roundoff. This refinement currently covers the bilinear cyclotron field map.

The separate sector-seam ambiguity remains an analytic-SC guard blocker. Ordinary zero-current transport continues to use its existing field evaluation. Genuine overlapping elements, MATCHRADIAL and a self-consistent periodic 6D covariance solver remain deferred. The machine provenance is the **72 MeV PSI Ring** regression, despite the user-requested `PSI-Injector2` storage directory.
