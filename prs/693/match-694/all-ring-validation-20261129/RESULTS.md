# All ring example validation

## Native RING validation: COF, MATCH and one-turn tracking

Fresh runs cover all eight curated cases in `~/git/rings/match-test`, on **one and two MPI ranks**. All runs use native OPALX, the original input parameters/maps and unchanged numerical acceptance limits.

Tested revision (now published in this PR): `e7d1fe5d452c5335e8b514a463ac9b6beb00acc8` in `~/git/opalx-match` (Release, Clang 21.1.8, Kokkos OpenMP, one OpenMP thread per MPI rank).

**Publication update:** PR #699 now includes the tested full-circle SYM=1 field-map fix, [`e7d1fe5d4`](https://github.com/OPALX-project/OPALX/commit/e7d1fe5d452c5335e8b514a463ac9b6beb00acc8). The remote branch and published PR head both match this exact commit. The 52 native validation runs below were performed on this revision, so the reported results apply to the current PR head.

| Case | COF (1/2 ranks) | MATCH (1/2 ranks) | Matched one-turn (1/2 ranks) | Full Qx / Qy |
|---|---|---|---|---|
| DBA, 250 MeV e− | pass | pass | pass, 256 particles | 0.7701075695 / 1.689536397 |
| FFA school six-cell, 180 keV e− | pass | pass | pass, 256 particles | 1.591966261 / 0.8731784072 |
| PSI Ring, 80 MeV p | pass | pass | pass, 256 particles | 1.109913083 / 0.9508322812 |
| PSI Ring, 100 MeV p | pass | pass | pass, 256 particles | 1.136021515 / 0.9323103773 |
| Injector 2, 868.5 keV p | pass | rejected: growing modes | not reached; MATCH rejects | unavailable (unstable) |
| Injector 2, 870 keV p | pass | rejected: growing modes | not reached; MATCH rejects | unavailable (unstable) |
| Injector 2, 2 MeV p | pass | pass | pass, 256 particles | 1.219487220 / 1.358975635 |
| Injector 2, 5 MeV p | pass | pass | pass, 256 particles | 1.244867786 / 1.516365076 |

**Summary:** 16/16 standalone COF runs converge. Six cases pass MATCH and complete matched-bunch one-turn tracking on both MPI sizes. Injector 2 at 868.5 and 870 keV converges to unstable periodic orbits; MATCH correctly rejects them, so their matched one-turn entrypoints stop before particle generation/tracking. Separate zero-emittance reference-only runs complete a directed turn at both energies and both MPI sizes; these are not matched-bunch tracking successes.

There are **52 native invocations**: 44 exit successfully and 8 stop at the explicit unstable-mode MATCH rejection (COF+MATCH and matched one-turn entrypoints for the two low-energy cases on both MPI sizes). No unexpected process failures were observed.

### Particle and numerical checks

All 12 accepted matched-bunch runs retain **256 finite particles, 256 unique IDs and full signed bunch charge**: −1 fC for the electron examples, +1 pC for the proton examples. The four reference-only runs also retain all 256 particles and charge. Every reported tracking success includes the native `completed directed turn 1` termination message and final HDF5 verification.

The reference-error columns measure native Boris transport at each input's supplied TRACK_DT. The COF closure tolerances apply to the independent DOP853 orbit solves.

| Case | Reference return-position error [m], 1 rank | 2 ranks | Largest MATCH periodic residual, 1/2 ranks |
|---|---:|---:|---:|
| DBA, 250 MeV e− | 3.140e-11 | 3.160e-11 | 5.957e-9 |
| FFA school six-cell, 180 keV e− | 1.493e-8 | 1.614e-8 | 8.825e-10 |
| PSI Ring, 80 MeV p | 2.270e-7 | 2.270e-7 | 8.415e-10 |
| PSI Ring, 100 MeV p | 5.321e-8 | 5.321e-8 | 2.341e-10 |
| Injector 2, 868.5 keV p (reference-only) | 1.326e-7 | 1.326e-7 | — |
| Injector 2, 870 keV p (reference-only) | 3.881e-8 | 3.881e-8 | — |
| Injector 2, 2 MeV p | 1.297e-7 | 1.297e-7 | 3.101e-10 |
| Injector 2, 5 MeV p | 6.781e-9 | 6.781e-9 | 1.129e-9 |

COF residuals satisfy each input's original componentwise position/momentum tolerances. Accepted MATCH covariance residuals remain below the unchanged `1e-7` periodic/symplectic limits; no eigenvalue snapping, map modification, or tolerance relaxation was used. COF solutions/spectra and accepted MATCH covariance matrices are identical across the two MPI sizes. The Gaussian sampler deliberately uses `seed + 100*rank`, so finite sampled clouds are not expected to match particle-by-particle across MPI sizes.

The HDF5 bunch coordinates are at common time in the moving frame; they are not directly equated with the fixed-section MATCH covariance. These runs verify closure, matching acceptance and one-turn particle transport, not statistical moment convergence or nonlinear long-term stability.

### Model and reproduction scope

Static magnetic RINGs, RF and self fields off; normalized RMS mode emittances `{2e-6, 7e-6}` m, without pi. Transverse coordinates are `(x,px,y,py)`, positions in metres and mechanical momenta `p/(mc)`; OPALX uses x/z horizontal and y vertical. The FFA case is the documented six-cell reconstruction with its supplied support bounds, not a validated physical-aperture model. Injector 2 uses the complete asymmetric map (SYM=1); PSI Ring uses the supplied eight-sector map. No overlap/space-charge validation is claimed.

The cases are integration examples outside `unit_tests`; no input-file unit tests were added. COF-only entrypoints for combined setup files were generated only in isolated audit copies by omitting MATCH. Original examples and maps remain byte-identical (SHA-256 checked).

From each case directory:

```sh
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-match.in --info 4

env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input one-turn.in --info 2
```

Repeat with `-n 2`. At the two unstable Injector 2 energies, use `one-turn-reference.in` for the separately labelled reference diagnostic. Input files are local testbed artifacts, not newly added PR files. Logs, exact launch records, input/map/executable hashes, machine-readable results and verification records are retained locally in `opalx-documents/prs/693/match-694/all-ring-validation-20261129`.


Local machine-readable results: [validation.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/all-ring-validation-20261129/validation.json). Verification: [verification.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/all-ring-validation-20261129/verification.json).

Published and read-back verified: [PR #699 validation comment](https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7256076357).
