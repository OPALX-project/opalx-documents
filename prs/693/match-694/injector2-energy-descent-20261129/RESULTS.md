# Injector 2: descending from 5 MeV toward 870 keV

**No valid MATCH was found at 870 keV on the four planar periodic-return branches checked.** Native COF converges there, but each branch has a real Floquet multiplier well outside the unit circle. The lowest confirmed MATCH reached from the 5 MeV family was **1.3583984375 MeV**. This is a result of the branches and solver continuation checked, not a proof of nonexistence of other stable orbits or a physical minimum matching energy.

## Commit and model

Committed source change: **e7d1fe5d452c5335e8b514a463ac9b6beb00acc8 — Support full-circle cyclotron field maps**, in /Users/adelmann/git/opalx-match, branch 694-add-named-match-command-part1. Working tree clean; not pushed. Uses Physics::pi and Physics::two_pi. C++ tests generate and remove their own temporary synthetic maps; no external fixture files or input decks are required. The reader already loads all nr*nt angular/radial samples, so no reader change was needed. Full-circle validation and signed-angle lookup were the missing support.

The complete nonsymmetric original ZYKL9Z map is retained, SYM=1, BSCALE=1, SHA-256 b57d553a528b24b2584944a9003ca5a8c5d946b56b11171aad24791d9dba19f7. No quadrant folding, averaging, field changes or acceptance-tolerance relaxation. New laboratory x/z is horizontal and y vertical, using the proper old-to-new rotation (x,y,z)->(x,-z,y). Momentums are mechanical p/(mc); lengths are metres. Energy is proton kinetic MeV; BEAM ENERGY uses total GeV.

These are static magnetic, zero-current, transverse 4D matching calculations. RF and self fields are off. The prescribed mode emittances remain {2e-6,7e-6} m, normalized RMS without pi. This does not test acceleration, radial-longitudinal matching, or a 3D space-charge equilibrium.

## Native energy continuation

Every point was evaluated by the actual OPALX executable, using the normal mpiexec launcher, one MPI rank and one OpenMP thread. Each successful COF supplied the next seed; only that seed was momentum-scaled. The physical map and its centre were fixed. COF was continued through rejected MATCH points rather than stopping at the first unstable spectrum. Failed COF steps were retried with smaller energy increments.

There were 21 native continuation attempts and 12 converged energy points. The original numerical settings were DOP853 DT=50 ps and FDSTEP={4um,4e-7mc,4um,4e-7mc}. Some low-energy NON_UNIT_CIRCLE classifications were marginal numerical differentiation errors. They were retested using smaller FDSTEP, with no change to the eigenvalue-modulus band 1e-8 or symplectic/periodic residual limits 1e-7.

| Kinetic energy [MeV] | MATCH | Full Qx | Full Qy |
|---:|---|---:|---:|
| 5 | Pass | 1.24486779 | 1.51636508 |
| 4.5 | Rejected: unstable vertical pair | — | — |
| 4 | Pass | 1.23549022 | 1.48453906 |
| 3.5 | Pass | 1.23125704 | 1.46248135 |
| 3 | Pass | 1.22260561 | 1.43781289 |
| 2.5 | Pass | 1.21948753 | 1.40361855 |
| 2 | Pass | 1.21948722 | 1.35897564 |
| 1.75 | Pass | 1.20840508 | 1.33875208 |
| 1.5 | Pass | 1.16936313 | 1.33258201 |
| 1.375 | Pass (refined FD) | 1.13610062 | 1.34391503 |
| 1.359375 | Pass (refined FD) | 1.08408380 | 1.38137019 |
| 1.358398 | Pass (refined FD) | 1.05586107 | 1.39186490 |

The 4.5 MeV rejection is distinct from the marginal numerical cases: the vertical multipliers are approximately -0.973142 and -1.027599, both real. MATCH passes again at 4 MeV.

At 1.375 MeV, FDSTEP/2 and FDSTEP/4 pass; decreasing DT alone did not remove the marginal modulus defect. At 1.359375 MeV, FDSTEP/4 passes. At 1.3583984375 MeV, use FDSTEP={1um,1e-7mc,1um,1e-7mc}, DT = 50 ps. MATCH residuals are symplectic 1.29237e-8, periodic 5.82661e-9, normalization 1.63085e-16. Its full tunes are Qx=1.0558610686390029, Qy=1.391864900756635.

Both independent checks pass at this lowest confirmed point: DT/2 gives periodic residual 5.92179e-9; FDSTEP/2 gives 3.01970e-10. Relative scaled covariance changes are 4.21322e-9 and3.38785e-8, respectively. Covariances are compared after dividing entry (i,j) by COF coordinate scales si*sj.

The next attempted point, 1.357421875 MeV, did not converge in this continuation. A separate retry with a secant predictor, DT = 25 ps and FDSTEP={0.5um,5e-8mc,0.5um,5e-8mc} also failed:

> Status=2 No admissible residual-reducing Newton trial. Last trial failure: No directed return within path budget. evaluations=150

This does not prove a bifurcation or the absence of another COF at that energy. The continuation did not form a connected solved sequence all the way to870 keV.

## Direct checks at exactly 870 keV

To check the requested endpoint independently of the stalled continuation, four low-energy periodic-orbit seeds were used. They were derived from the previously found868.5 keV branches, followed by native COF at870 keV. All four converge but fail MATCH:

| Branch | Section radius [m] at30 degrees | Radial momentum [p/(mc)] | Growing multipliers | MATCH |
|---|---:|---:|---|---|
| A | 0.306613971 | -0.002248110 | -8.512824, 12.492177 | Rejected |
| B | 0.328972490 | 0.009451828 | 689.293641, 1197.263938 | Rejected |
| C | 0.287857051 | -0.010543322 | 54.281156, -516.554490 | Rejected |
| D | 0.326834909 | 0.012503249 | -371.341663 | Rejected |

Branch A's full spectrum is approximately {-8.512823505,-0.117469839,12.492176725,0.080050101}. A positive-definite periodic covariance satisfying M Sigma M^T=Sigma requires a spectrum on the unit circle. These multipliers prevent such a covariance on this branch; this is not a marginal1e-8-band rejection.

Branch A was checked with two MPI ranks: maximum multiplier difference from the one-rank result is 1.78e-15. Independent DT/2 and FDSTEP/2 checks retain the same instability; maximum multiplier changes are 1.75e-9 and3.84e-8. Branches B-D were independently checked on one rank; their listed multipliers are approximate and were not used for a convergence-accuracy claim.

The runnable diagnostic inputs are in [injector2-870kev](/Users/adelmann/git/rings/match-test/injector2-870kev). cof-only.in succeeds; cof-match.in and the matched-bunch one-turn.in stop with:

> MATCH requires two stable, well-conditioned oscillatory modes.

Matched-bunch tracking was therefore not performed. A separate explicitly labelled zero-emittance reference diagnostic completes one directed turn on one and two ranks, retaining 256 finite particles with unique IDs and charge 1e-12 C; reference return-position error is 3.88110e-8 m. That check validates reference transport, not matching or finite-emittance moment preservation.

## Files and reproduction

Inputs and maps under rings/match-test contain no scripts. The four original examples and the passing 5 MeV case are preserved. All continuation inputs, logs, COF/MATCH snapshots and HDF5 outputs are outside the input package under this report's runs directory. No Python was authored or executed; the JavaScript continuation runner here only launches native OPALX and prepares input files.

Run from /Users/adelmann/git/rings/match-test/injector2-870kev, using the rebuilt executable:

```sh
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-only.in --info 4
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-match.in --info 4
# MATCH rejects the selected unstable branch; repeat with -n 2 for MPI.
```

The nearest confirmed matching calculation can be rerun from [lowest-fd-quarter](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-energy-descent-20261129/runs/lowest-fd-quarter) using cof-match.in. Its parameter entrypoint retains the same map via ../fieldmap.

[validation.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-energy-descent-20261129/validation.json) contains spectra, coordinates, covariance diagnostics, MPI/refinement comparisons, map and executable hashes. [energy-scan.csv](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-energy-descent-20261129/energy-scan.csv) gives the converged sampled points; continuation.json/log retain all rejected and failed attempts. The continuation runner is continue-energy.mjs. Code validation remains191/191 CTest targets (16 MPI), plus all 6 focused cyclotron targets after the Physics constant cleanup. This energy study changed no OPALX source and made no additional commits or pushes.
