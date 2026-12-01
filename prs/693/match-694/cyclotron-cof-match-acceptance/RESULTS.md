# Direct 72 MeV COF -> MATCH acceptance check

Added the following command immediately after COF in
`/Users/adelmann/git/rings/PSI-Injector2/match-zero-current/cof.in`:

```text
MATCHED: MATCH,
    ORBIT=ORBIT,
    MODEEMITTANCES_N={2e-6, 7e-6},
    OUTPUT="matched.json";
```

These are positive example normalized RMS emittances [m] for the existing
transverse 4D command. They do not alter the orbit/map and do not implement
radial-longitudinal matching. All prior COF DT/FDSTEP/SCALES/section/species,
lattice and field-map values are unchanged. No OPALX code or tolerance changed.

## Actual OPALX execution

Executed the existing `/Users/adelmann/git/opalx-match/build_openmp/src/opalx`
binary directly, with the configured MPI launcher, from match-zero-current:

```sh
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false \
  /opt/homebrew/bin/mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx \
  --input cof.in --info 4
```

Repeated with `-n 2`, all other arguments/settings unchanged. No standalone
cyclotron driver was used. Both runs completed COF and then rejected MATCH.
Both launcher exit codes were 156; OPALX called MPI_Abort with code -100. The
COF JSON results were identical across rank counts. cof.json was written;
matched.json was not created.

Exact one-rank output:

```text
OPAL-X[4]> One-turn eigenanalysis: UNSTABLE (growing eigenvalue)
OPAL-X[4]> Maximum relative eigenpair residual: 9.672108838647617e-17
OPAL-X[4]> Scaled packed-basis reciprocal condition: 0.4300105238972445
OPAL-X[4]> Mode 1: fractional phase 0.1066170046415021, conjugate branch 0.893382995358498
OPAL-X[4]> Mode 2: off unit circle; no stable tune reported
Error> *** User error detected by function "MATCH"
Error>     MATCH requires two stable, well-conditioned oscillatory modes.
```

## First failed acceptance gate

MatchedCovariance.cpp:111–113 requires a Stable spectrum with two oscillatory
modes. LinearMapEigenAnalysis.cpp:69–72 classifies a growing eigenvalue when
`abs(lambda)>1+modulusTolerance`; the unchanged default tolerance is 1e-8.
MATCH applies a canonical similarity transformation, which preserves the
mathematical eigenvalues. The COF-exported conjugate pairs are:

| Pair | Eigenvalue | Modulus | Absolute modulus error | Unit-circle band |
|---|---|---:|---:|---|
| Radial | 0.5867137560521678 +/- 0.8114933790184159 i | 1.0013763207363997 | 1.3763207363997054e-3 | FAIL: >1e-8 |
| Vertical | 0.7838872394597334 +/- 0.6209032097033498 i | 1.0000000000038616 | 3.8615777242512195e-12 | PASS |

The radial modulus error exceeds the numerical band by approximately 137632.
COF's reported eigenpair residual 9.67e-17 and basis reciprocal condition 0.4300
are well within their criteria (1e-10 residual ceiling, 1e-10 rcond floor). The
preceding energy-drift gate also passes: 3.715076191089118e-11 versus 1e-8.
The first rejection is thus the growing/off-unit-circle radial pair, not poor
basis conditioning or energy drift.

The later MATCH phase-separation, symplectic residual, covariance/SPD and
periodicity checks are not reached. This is **not the sector-seam isolation
check**: the ordinary COF -> transverse MATCH input path does not invoke the
strict analytic-SC guard. The result establishes rejection of this computed
map, not physical instability or the cause of its numerical map error.

## Reproducibility and scope

Before/after input snapshots: cof-before-match.in, cof-with-match.in. Commands:
command-rank1.json and command-rank2.json. Raw output: opalx-rank1.log and
opalx-rank2.log; cleaned review copy: opalx-rank1.txt. COF snapshots:
cof-rank1.json and cof-rank2.json. Machine-readable measurements: result.json.

The executable banner retains its configure-time parent revision d9762b332c8d;
it is the already validated build made before committing the 6D module. The
current checkout is d5d49543b and the relevant COF/MATCH/4D eigenanalysis sources
have no changes between those revisions. No executable or source was changed
for this experiment. No unit_tests/input-file tests were added or rerun.
Nothing was committed or pushed.
