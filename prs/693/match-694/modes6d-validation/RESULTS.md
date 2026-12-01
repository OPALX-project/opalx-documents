# Stable 6D modes and normalization: review results

Implemented in `/Users/adelmann/git/opalx-match` on branch
`694-add-named-match-command-part1`, based on
`d9762b332c8d4d921dfd70c2737fcca2863ef0ed`. Published as commit `d5d49543bf8fcf392395543997d4173050b4dab3` and pushed to the branch above. Issue #694 was updated and read back successfully; it remains open. The working tree is clean.

## Implemented behavior

`src/Algorithms/CanonicalModes6D.h/.cpp` provides host canonical 6D matrix and TPS
analysis, using the existing real double LAPACK dependency. It classifies
non-symplectic, growing, non-unit-circle, marginal, degenerate and ill-conditioned
cases separately. Only three resolved stable conjugate pairs expose a normalized
basis. Both Krein signs are accepted. Principal phases are not laboratory-plane
labels or full tunes.

For physical canonical coordinates `(q1,p1,q2,p2,q3,p3)`, positions use metres,
momenta use species `p/(mc)`, and normalized RMS mode emittances use metres,
without a pi factor. The real basis satisfies `S^T J S=J` and constructs
`Sigma=S diag(eps1,eps1,eps2,eps2,eps3,eps3) S^T`; the result is checked for SPD and
periodicity. Numerical coordinate scaling carries `D^T J D`, including unequal
per-pair action scales.

A Cholesky/real skew-Schur Williamson decomposition reconstructs SPD covariances
and supplies a canonical basis for restoring prescribed eigenemittances. Equal
eigenemittances are allowed, with a nonunique basis. Its ordering is increasing
input eigenemittance, not physical mode identity. Explicit phase-independent
subspace matching reorders stable particle-map modes against a reference and
rejects ambiguous assignments and Krein-sign changes. Prescribed actions then
follow reference identity rather than phase order.

The TPS adapter requires a first-order origin-preserving map with exactly equal
canonical input/output metadata and explicit interleaved pairs. It undoes local
coordinate scales once. Return-time, frame, reference or gauge identification is
not implicit. Different transit boundary charts are rejected.

## Validation

| Check | Result |
|---|---|
| Full configured CTest suite | **186/186 PASS**, 70.15 seconds |
| Multi-rank CTest targets | **15/15 PASS**, two ranks |
| New regression cases | **17/17 PASS** on one and two ranks |
| Deterministic coupled-map sweep | 24 distinct maps/covariances per rank |
| Skipped tests | 0 |
| Full build | PASS, zero compiler warnings |
| Focused TPS Doxygen | PASS, zero warnings |
| Clang-format and diff checks | PASS |
| Tested source snapshot | All six files unchanged through final validation |

The C++ fixtures cover independent rotations with both Krein signs, fully
coupled symplectic similarities with known invariant covariances, arbitrary
numerical scales, common scales of 1e-150 and 1e150, extreme physical squeezes,
hyperbolic and complex-quartet instability, noncanonical unit-circle spectra,
integer/half-integer and Jordan modes, phase degeneracy and poor conditioning.

Williamson checks include independent trace invariants of `(J Sigma)^(2p)` for
p=1,2,3, known eigenemittances, reconstruction, equal actions, covariance mixing,
action restoration and both existing analytic space-charge kick profiles. TPS
checks include local scaling, ambient truncation preservation, boundary
metadata, convention, units, order, affine and finite-value rejection. Additional
checks cover explicit mode tracking, forged public snapshots and exact
rank-to-rank agreement for deterministic fixtures.

## Numerical acceptance and review

No existing implementation or tolerance was changed. New modulus (1e-8),
eigenpair residual (1e-10), basis reciprocal condition (1e-10), canonical/periodic
residual (1e-7), and phase separation (1e-6 turns) defaults follow the existing
4D numerical budgets. The new phase guard also covers half-integers and pair
collisions. Relative symplectic cancellation below 1e-10 is rejected. Mode
tracking's minimum overlap 0.5 and assignment gap 1e-3 are explicit adjustable
assignment policies, not physical error estimates. Regression expectations are
substantially tighter for well-conditioned known solutions (typically 1e-12 to
1e-11; independent action trace invariants 2e-10 relative).

An initial extreme-squeeze fixture exposed spurious skew-diagonal roundoff from
contracted products. The implementation now uses the exact zero skew diagonal
and the upper triangle for canonical basis residuals; no tolerance was relaxed.
Test chart metadata and a zero-entry perturbation fixture were also corrected.
Final review checked scaling, Schur-pair orientation, signed canonical basis,
public snapshot validation, zero-map handling and empty bases on rejection.

## Limits and next step

This is a host analysis/normalization building block. It does not solve the
self-consistent periodic covariance problem, establish periodic boundary chart
identification, calculate collective envelope stability, add MATCH attributes,
or select a neutral longitudinal branch. Repeated/near-resonant modes are
conservatively unsupported, rather than declared physically unstable. Extremely
poor or nonrepresentable numerical scales produce explicit failures. CUDA/HIP
execution was not tested locally; no device kernel or parallel scheduling was
changed. Existing 4D analysis and transport behavior remain unchanged.

Overlapping-element transport remains deferred, with the existing restrictions
intact. Next work is explicit periodic-boundary validation and the nonlinear
periodic covariance solver/longitudinal constraints before MATCH wiring.

## Reproduction and records

Use the existing configured toolchain/dependencies and CTest launcher:

```sh
cmake -S . -B build_openmp
cmake --build build_openmp -j 8
env OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8
cmake --build build_openmp --target tps_docs
```

Records in this directory: `configure.log`, `build.log`, `focused-tests.log`,
`unit-tests.log`, `last-test.log`, `ctest-inventory.json`, `doxygen.log`,
`doxygen-warnings.log`, `tested-source-sha256.json` and `result.json`.
`collect_validation.py` verifies hashes, test/rank counts, absence of skips and
warnings, formatting and diff checks. Python uses `/Users/adelmann/.venv-h6`.
