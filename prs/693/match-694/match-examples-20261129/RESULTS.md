# Four zero-current matching examples — validation

Date: 2026-11-29. Inputs: [match-test](/Users/adelmann/git/rings/match-test).
Validated using the actual [OPALX executable](/Users/adelmann/git/opalx-match/build_openmp/src/opalx), Release, Clang 21.1.8, Kokkos OpenMP, one OpenMP thread, one and two MPI ranks. Source checkout at df8c55c790cf76685f69b14dab16567ddc9433c6, clean. The binary was built before the grid-fix commit and its embedded revision is eabe36ea9; it includes the grid fix committed as df8c55c79. Executable SHA-256: c8322860f3fac2cfe4a57fd9ed46cfd7db93670740d125ed18adcf112299b230.

All four standalone cof-match.in inputs passed. All eight one-turn runs (four lattices, one/two ranks) passed COF, MATCH, MOMENTS distribution creation and native directed-return tracking. Native logs confirm completed directed turn 1. Final HDF5 datasets have 256 finite particles, 256 unique IDs and the full prescribed signed charge (relative summation error below 3e-15), with no losses. COF and MATCH JSON are byte-identical between ranks. Reference momentum-magnitude drift is at most 3.4306e-14.

| Case | Kinetic energy [MeV] | Full Qx / Qy | MATCH periodic residual | Particles, rank 1 / 2 | Max reference return error [m] |
|---|---:|---:|---:|---:|---:|
| dba | 250.000 | 0.770107569 / 1.689536397 | 5.9566e-9 | 256 / 256 | 3.1596e-11 |
| psi-ring-80 | 80.0000 | 1.109913083 / 0.950832281 | 8.4149e-10 | 256 / 256 | 2.2703e-7 |
| psi-ring-100 | 100.000 | 1.136021515 / 0.932310377 | 2.3410e-10 | 256 / 256 | 5.3213e-8 |
| ffa-6cell | 0.180000 | 1.591966261 / 0.873178407 | 8.8246e-10 | 256 / 256 | 1.6136e-8 |

Return error is the laboratory norm of native reference return position minus the COF launch; it is reported as a diagnostic. The native integrator is Boris, while COF uses DOP853. These results validate the numerical chain, not an accelerator aperture or a measured lattice model.

## Numerical refinement

Independent COF time-step halving and FDSTEP halving pass MATCH for every final input. No acceptance tolerances changed: eigenvalue modulus band 1e-8, symplectic and periodic residual limits 1e-7. The table uses the relative Frobenius change of covariance after dividing component ij by the product of COF coordinate scales si*sj. Full tunes are compared by their horizontal/radial and vertical labels, not sorted mode phase.

| Case | Scaled covariance change, DT/2 | Scaled covariance change, FDSTEP/2 | Max full-tune change |
|---|---:|---:|---:|
| dba | 1.4477e-9 | 4.0839e-9 | 6.4718e-10 |
| psi-ring-80 | 9.1528e-9 | 2.7009e-9 | 7.1906e-10 |
| psi-ring-100 | 2.4520e-9 | 2.0175e-9 | 4.0267e-10 |
| ffa-6cell | 7.7364e-10 | 3.0136e-9 | 4.2748e-10 |

DBA initially used COF DT=25 ps and the previously validated FDSTEP={3e-5,0.014707103299124946,3e-5,0.014707103299124946}. The baseline and DT/2 passed. FDSTEP/2 at 25 ps was rejected: maximum eigenvalue modulus error 3.01597156e-8 exceeded 1e-8. Repeating at 12.5 ps passed; DT=6.25 ps with the original FDSTEP also passed. Final DBA COF_DT=12.5 ps therefore supports both refinements independently. Native TRACK_DT remains 25 ps. This is numerical differentiation sensitivity; no tolerance relaxation or map projection was introduced. Exploratory runs, including the rejection, remain in runs/initial-dba-* and runs/dba-*.

## Input contents and assumptions

- Exactly 15 .in files plus fieldmap/psi-ring.dat, with no scripts, logs or generated outputs in match-test. Both Ring energies share the same byte-identical original S03AV map (SHA-256 0bd65560cfe7c92df55e64a17058d6d856cc3b75d4737a2a100bcbbe97b0d305), unchanged geometry and field normalization. Ring seeds alone were estimated by momentum scaling the 72 MeV orbit, then solved by COF. The section lies at azimuth 0.3 rad, inside SM0.
- Each case has setup.in (parameters, source, COF, MATCH), cof-match.in (no particle sampling), and one-turn.in (COF/MATCH then native one turn). Lattice includes are local or shared. Inputs must run with the case directory as working directory.
- One bunch, 256 particles, seed 20261129, static magnetic fields, RF off, FIELDSOLVER TYPE=NONE. Normalized RMS mode emittances are {2e-6,7e-6} m, without pi, in increasing positive-imaginary fractional mode phase order. This order is not necessarily horizontal then vertical.
- Coordinate order is (x,px,y,py): positions in metres and mechanical momenta normalized by mc. Laboratory x/z is horizontal and y vertical. Positive SIGMAZ/SIGMAPZ are prescribed; all correlations are initially zero except the transverse MATCH block. This is a transverse 4D equilibrium, without longitudinal or analytic space-charge matching. Overlap handling for analytic space-charge matching remains deferred.
- DBA is a stable non-achromatic six-cell double-bend benchmark, not a claimed achromat. Its tiny longitudinal widths reproduce the earlier transverse baseline. Geometry is unchanged from dba-lattice/dba-match-1/moments-track-256/one-turn/track.in.
- PSI inputs use total BEAM ENERGY [GeV] = PMASS + kinetic MeV/1000; the models are the PSI Ring, despite the historical source directory PSI-Injector2/match-zero-current. Longitudinal widths: 1 mm and 1e-5 p/(mc).
- FFA is the six-cell MURA 180 keV, k=1.16 reconstruction from FFA-School-26/opalx/school-6-cell/school-6-cell.in, using native analytic fields and the original asymmetric Enge coefficients. The published k=0.7 waveform is reused at k=1.16 as an assumption. Its field-support bounds do not describe the historical chamber: the reference orbit reaches about 0.5526 m, beyond the historical 0.55 m outer radius. Longitudinal widths: 0.1 mm and 1e-5 times reference p/(mc). No field normalization or aperture was adjusted for acceptance.
- All three physical lattices were compared with their source definitions after removing comments/whitespace and substituting the Ring map path: identical physics definitions. No OPALX source changes, commits or pushes were made.
- Final native HDF5 is in a moving bunch frame at common laboratory time. It must not be subtracted directly from fixed-section MATCH covariance to claim moment preservation. These finite-sample nonlinear tracking runs are transport smoke checks, not statistical-convergence studies or 6D equilibria.

## Reproduction

Run from a case folder. Substitute dba with psi-ring-80, psi-ring-100 or ffa-6cell, and use -n 2 for MPI validation. An installed opalx can replace the absolute executable path.

```sh
cd /Users/adelmann/git/rings/match-test/dba
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-match.in --info 4
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input one-turn.in --info 2
```

OPALX generates outputs in its working directory, including visualization data. The validation runs used independent copies of the input tree under this report's runs/np1 and runs/np2, so the delivered package stays input-only. Numerical refinements are in runs/dt-half and runs/fd-half. Full metrics, input and executable hashes are in [validation.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/match-examples-20261129/validation.json). Native FFA tracking is comparatively expensive because analytic field evaluation and particle boundary refinement dominate; timings here are concurrent validation runs, not performance benchmarks.

## Injector 2 additions

The subsequent [Injector 2 validation](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-20261129/RESULTS.md) adds a passing 5 MeV full-map COF/MATCH/one-turn example, plus a separately labelled 868.5 keV unstable-orbit diagnostic. The four original examples above remain unchanged.
