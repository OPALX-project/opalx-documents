# Injector 2 at 2 MeV

The 2 MeV case passes native COF and transverse MATCH. The matched 256-particle bunch completes one directed turn on one and two MPI ranks, with all particles finite, unique IDs, and the full 1 pC bunch charge retained. The code, original field map, and acceptance tolerances remain unchanged.

The input-only example is [injector2-2mev](/Users/adelmann/git/rings/match-test/injector2-2mev). It uses the complete asymmetric ZYKL9Z map with SYM=1 and BSCALE=1. All runs use the static magnetic field with RF and self fields disabled. The prescribed normalized RMS mode emittances remain 2 and 7 micrometres, without a pi factor. Longitudinal widths remain prescribed separately; this is transverse matching.

## Native optics and matching

| Quantity | Result |
|---|---:|
| Proton kinetic energy | 2 MeV |
| Closed-orbit radius at 30 degrees | 548.946587 mm |
| Radial momentum at the section | -0.01263734278 p/(mc) |
| Full horizontal tune | 1.21948722026 |
| Full vertical tune | 1.35897563517 |
| MATCH periodic residual | 3.10e-10 |
| MATCH symplectic residual | 6.39e-10 |
| Existing periodic and symplectic limits | 1e-7 |
| One-turn path length | 3.86137004 m |
| One-turn reference flight time | 197.582538 ns |

Both eigenvalue pairs lie on the unit circle within the existing spectral acceptance band. Their approximate values are 0.190545158 +/- 0.981678432i and -0.632451587 +/- 0.774599890i. Native COF and MATCH JSON outputs are identical on one and two ranks.

The baseline retains DOP853 with DT=50 ps and FDSTEP={1 micrometre, 1e-7 p/(mc), 1 micrometre, 1e-7 p/(mc)}. COF position and momentum residual/correction tolerances remain 1e-10. Independent DT/2 and FDSTEP/2 runs both pass MATCH. Their relative changes in the scaled covariance are 1.77e-10 and 1.41e-9. The full tunes change by at most approximately 1.3e-9 across these checks.

## Native one-turn tracking

Matched-bunch and separate zero-emittance reference runs pass on both MPI sizes. Native Boris particle tracking uses DT=10 ps. Each run retains 256 finite particles, 256 unique IDs, and charge 9.999999999999978e-13 C.

The reference return-position error is 130 nm with particle DT=10 ps and 7.2 nm with DT=5 ps. The independent matched-bunch run at DT=5 ps also retains every particle. These are measured particle-integration errors, separate from the tighter closed-orbit tolerances of the DOP853 COF calculation. This two-resolution check does not establish a formal convergence order.

The existing Gaussian sampler uses the configured seed plus 100 times the MPI rank. Thus the finite sampled particle clouds differ across MPI sizes; equality of individual particle trajectories is not claimed. The optics snapshots and the reference trajectory agree across the rank counts. The HDF5 bunch output is at common time in the moving frame. It is not directly compared with the fixed-section MATCH covariance to claim preservation of all finite-emittance second moments.

## Field bump and radial regions

The unmodified map contains a localized field bump near radius 0.36 m at 0-degree azimuth. The 0-degree profile reaches approximately 2.05 T; the corresponding 90-degree profile remains near 1.04 T. The bump therefore also demonstrates why retaining the full asymmetric map matters.

The diagnostic orbit sampling gives these radial ranges:

| Kinetic energy | Minimum radius [mm] | Maximum radius [mm] |
|---|---:|---:|
| 870 keV, previously selected branch A | 291.539 | 514.690 |
| 2 MeV, accepted MATCH | 536.661 | 680.575 |

The 2 MeV orbit lies beyond the radial bump region in the displayed profiles. The 870 keV orbit crosses that region. This observation is consistent with investigating the bump as the source of the low-energy instability. It does not isolate causality by removing or varying the bump; no field modification was made.

![Closed-orbit radial excursions and original field profiles](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-2mev-20261129/field-regions.png)

The left panel shows radial excursions over one azimuthal revolution, beginning at the native 30-degree section. The right panel shows three azimuthal slices through the original map. Shaded bands mark each orbit's full radial range, not its position at every azimuth. No field averaging is used in transport. A separate high-resolution polar RK4 diagnostic samples the unmodified OPALX reader from native COF seeds; all reported acceptance decisions and bunch transport results come from native OPALX. The vector figure is available as [PDF](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-2mev-20261129/field-regions.pdf).

## Run the example

From `/Users/adelmann/git/rings/match-test/injector2-2mev`:

```sh
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-match.in --info 4

env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input one-turn.in --info 2
```

Repeat with `-n 2` for MPI. The input package contains seven .in files and shares the existing fieldmap directory. Validation outputs, diagnostic programs, figures, and this report remain outside unit_tests and the input package.

[validation.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-2mev-20261129/validation.json) records optics, refinements, particle counts, charge, and reference errors. [verification.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-2mev-20261129/verification.json) records 16 successful diagnostic checks. [provenance.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-2mev-20261129/provenance.json) records the executable checkout, settings, and map identity. No Python was used, and no source changes, commits, or pushes were made.
