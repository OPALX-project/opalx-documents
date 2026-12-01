## Objective

Add a named `MATCH` command, following the existing `COF` command, to compute a periodic beam covariance around a closed orbit before generating particles. Implement this separately from #692 and PR #693.

COF supplies the reference orbit; MATCH supplies the matched second moments. DISTRIBUTION samples the result. For linear transport the matching condition is

`Sigma = M_turn * Sigma * transpose(M_turn)`.

In addition to the lattice, the user must prescribe emittances. 

## Implementation status — 2026-11-26

**Stage 1 is implemented and pushed** on `694-add-named-match-command-part1`:
[Add named MATCH for zero-current transverse ring covariance](https://github.com/OPALX-project/OPALX/commit/6e6ce12dd65f74dfc798b16e973b197add50cdf1). The branch also contains the prerequisite merges of PR #693 and PR #698.

Completed:
- Typed, independent COF optics snapshots, retaining the existing launch accessor and identifying each COF execution. MATCH consumes typed data, without JSON parsing or an implicit orbit solve.
- Local mechanical-to-canonical tangent conversion using section-normal magnetic field, charge and rest energy; no relabelling of mechanical momenta as canonical.
- Host TPS/LAPACK matched transverse 4D covariance, normalized RMS mode eigenemittances in metres without a pi factor, sorted by ascending positive-imaginary fractional phase. Checks cover symplecticity, basis normalization, SPD and covariance periodicity; unsupported marginal/near-degenerate/unstable cases fail explicitly.
- Named MATCH command, stdout covariance/conventions/residuals, independent result lookup, optional atomic version-1 `opalx.transverse_match` JSON, typed numeric/error MPI broadcasts and Doxygen mathematics.

Validation:
- **177/177 CTest unit tests pass**, including one-/two-rank C++ numerical and command fixtures. Unit tests do not run OPAL input files.
- Doxygen generation passes with an empty warning log. User Guide text is prepared and rendered in the separate local manual checkout; those manual changes are not part of the OPALX commit.
- Standalone integration testing is in local `~/git/dba-lattice/dba-match-1`, separate from unit_tests. DBA DT/FD refinement, fresh repeated solves and one-/two-rank comparisons pass for accepted settings; repeated and one-/two-rank JSON are identical. At DT=2.5e-11 s and positional FDSTEP=3e-5 m, symplectic/periodic residuals are approximately 1.35e-9/1.76e-9.
- Halving the positional FD step to1.5e-5 m exposes hard-edge difference noise (maximum eigenvalue-modulus error about3.02e-8) and is rejected by the unchanged1e-8 spectral band. No tolerances were relaxed.

**Not implemented yet:** MATCH-based particle generation through a DISTRIBUTION result attribute, source/beam integration and its initial restrictions, and the production section/common-time sampling conversion. Standalone DBA one-turn distribution validation is now completed as described below; it supplies SIGMA/CORR explicitly through the existing sampler. This issue remains open.

The initial generation target remains **exactly one bunch in a static magnetic RING**. No 6D/cyclotron radial-longitudinal or space-charge equilibrium is claimed.

## Initial supported scope

**The initial implementation deals with exactly one bunch in a RING.** It targets periodic equilibrium around a named COF orbit in a static magnetic ring. Multi-bunch injection, multiple beams, cathode emission and transfer-line matching are outside this first implementation. Implement this feature separately from the TPS migration in #692 / PR #693.

- Stable, zero-current transverse 4D matching, with explicit mode-emittance conventions.
- Prescribed longitudinal distribution, clearly reported as a transverse match rather than a fully matched 6D bunch.
- Reuse first-order TPS transport, the existing LAPACK backend, and the existing full-covariance MultiVariateGaussian sampler.
- Perform map construction and matching on the host. 

A static magnetic ring does not generally provide longitudinal focusing. Do not assume a positive-definite periodic 6D covariance exists. The old OPAL cyclotron matcher couples radial and longitudinal coordinates and cannot be reproduced by the current transverse 4D eigenanalysis alone. For a cyclotron we need to change the matching i.e. introduce a flag.

## Command and result design

Implemented stage-1 syntax:

```text
orbit: COF, LINE=ring, BEAM=beam, ...;
matched: MATCH, ORBIT=orbit, MODEEMITTANCES_N={eps1, eps2},
    OUTPUT="matched.json";
```

`MODEEMITTANCES_N` contains two normalized RMS mode eigenemittances in metres, without a pi factor. Scope is fixed to zero-current transverse4D; DIMENSION/SPACECHARGE attributes are not exposed. Distribution integration is still planned, for example `bunch: DISTRIBUTION, TYPE=MULTIVARIATEGAUSS, MOMENTS=matched, ...;`; that attribute is not implemented.

- [x] Implement and display to stdout a numerical matched-covariance matrix.
- [x] Establish a validated canonical conversion or the appropriate noncanonical symplectic form before normalizing eigenmodes. Mechanical momenta/slopes must not simply be relabelled canonical.
- [x] Define mode ordering, eigenvector normalization, emittance units, geometric/normalized and pi conventions, and the policy for degenerate or marginal modes.
- [x] Add a named command with an independent successful result snapshot and optional JSON diagnostics. 

- [ ] Reuse `TYPE=MULTIVARIATEGAUSS` with a new `MOMENTS=matched` reference to a named MATCH result; MATCH supplies the transverse covariance. Accept prescribed longitudinal inputs for the initial 4D match.
- [ ] Connect the result to DISTRIBUTION and TRACK through the existing beam/source pipeline. For the supported single-bunch RING case, inherit the reference launch from MATCH; validate any separately specified INITIALORBIT instead of allowing inconsistent selections. Avoid implicit element mutations.

# (For Later) Distribution, emission and beam integration audit

Source review at `d6b43dc9b` found the following integration constraints. These are design findings, not newly reproduced runtime failures.

The existing ownership chain is `BEAM -> source list -> EMISSIONSOURCE -> DISTRIBUTION -> per-source sampler`. MATCH supplies optics/covariance data through this chain; it must not bypass it or take ownership of particle counts, macrocharge, source timing or source placement.

- Distribution objects are registry-owned and may be reused. Resolve and validate MATCH against the actual beam/source, and retain independent sampler data rather than mutating shared distribution covariance/reference state.
- `MULTIVARIATEGAUSS` supports delayed one-shot injection through source `T0`, even when `EMITTED=FALSE`. INITIALORBIT currently requires one fresh beam and rejects ongoing emission. A covariance at the COF section does not define injection into an evolving reference frame.
- INITIALORBIT is currently a single launch state, not a per-beam mapping. OPALX otherwise has per-beam containers and source lists, including decay daughter containers that receive particles only from their parent process. Do not silently apply one MATCH orbit to multiple beams.
- Each source samples independently and adds `R0/P0` after sampling, before orbit placement. Different source centroids contribute additional covariance to the combined bunch; individually matched source shapes do not establish a matched total bunch.
- The existing full-covariance MultiVariateGaussian constructor does not retain the Distribution pointer used by delayed emission. Its covariance setter updates the matrix without updating sigmas used for sampling bounds. Extend the source-aware setup coherently; do not blindly substitute that constructor or setter.
- Distribution setup reconstructs sigmas/correlations per source. Apply the resolved covariance at the correct setup stage, keeping covariance, sigmas and bounds consistent.
- A potential existing particle-count gap needs a focused test: allocation falls back to BEAM::NALLOC when distribution counts are unspecified, while sampler setup passes NPARTDIST directly, which can be zero. No runtime reproduction is claimed here. Matching must not conceal or duplicate particle-count/charge handling.
- Restart restores saved particles. It must not resample them or apply a fresh MATCH placement.

## Initial generation restrictions

Validate these restrictions before particle generation and preferably before allocation, with clear diagnostics:

- [ ] Exactly one bunch, one BEAM/container and one EMISSIONSOURCE, in a RING compatible with the named COF result. No multi-beam/multi-bunch generation or decay-chain setup in this initial MATCH launch path.
- [ ] A fresh run with ordinary particle tracking; reject MATCH-based initialization on restart, reuse of an already populated bunch, or the separate SPECTRALTUNES path. Do not change ordinary non-MATCH behavior.
- [ ] `TYPE=MULTIVARIATEGAUSS`, `EMITTED=FALSE`, source `T0=0`, `EMISSIONMODEL=NONE`, `EKIN=0`, and zero source `R0/P0` offsets. No delayed injection, cathode emission or file-based particle generation.
- [ ] Explicit positive integer NPARTDIST and valid existing BEAM allocation/charge settings. Preserve the existing macrocharge convention; report the actual total charge and particle count. MATCH must not silently alter counts or charge weights.
- [ ] COF/MATCH determines the reference launch time. Source T0 remains an injection timing setting and must not be conflated with that time.
- [ ] Retain existing BEAM polarization and other supported source-independent initialization. Validate unsupported processes explicitly, consistently with COF restrictions.
- [ ] Combine the matched transverse covariance with explicitly prescribed longitudinal data; clearly report that only the transverse distribution is matched.

Nonzero centroid offsets, multiple sources, delayed injection and per-beam MATCH associations require separate supported policies and tests before these restrictions are relaxed.

## Coordinate conversion and sampling

- [ ] Derive and document `Sigma_sample = C * Sigma_map * transpose(C)`, including coordinate ordering, momentum units, reference frame and section-arrival-time versus common-time coordinates where applicable.
- [ ] Validate symmetry, finiteness and positive definiteness before Cholesky sampling; explicitly define the policy for zero emittance/semidefinite inputs.
- [ ] Define whether requested emittances describe the untruncated Gaussian model or the sampled bunch. Finite Gaussian cutoffs change second moments.
- [ ] Reuse existing sampling infrastructure; do not introduce another random-number engine.

## Validation and acceptance

- [x] Analytic uncoupled periodic Twiss covariance and coupled transformed-rotation tests recover prescribed mode emittances.
- [x] Verify covariance periodicity on an independent final transport pass with scale-aware documented tolerances.
- [ ] Cover unstable, marginal and unsupported degenerate maps; invalid emittances and nonfinite/indefinite covariances; mismatched or stale named results.
- [ ] Test coordinate/unit conversions, reference momentum changes and orbit placement.
- [ ] Recover the full sampled covariance statistically, including the selected cutoff/mean-adjustment policy, on one and multiple MPI ranks.
- [x] Add a reproducible OPALX ring example with direct-tracking checks and integration/finite-difference refinement. Separate linear-model matching error from finite-amplitude nonlinear evolution. Standalone DBA testbed; production MOMENTS integration remains below.
- [ ] Document the mathematics in Doxygen and the workflow, conventions and limitations in the User Guide.

Additional end-to-end integration tests required by the audit:

- [ ] Parse and execute a complete RING input through BEAM/SOURCES/EMISSIONSOURCE/DISTRIBUTION to particle generation; verify inherited COF launch, prescribed longitudinal data and resulting covariance in the correct frame.
- [ ] Reject delayed emission even with EMITTED=FALSE, cathode emission, nonzero offsets/EKIN, unsupported emission models, multiple sources/beams/bunches, incompatible ring/reference and unsupported generation modes before any particles are created.
- [ ] Test source T0 versus nonzero COF launch time explicitly; verify no double placement or reference-momentum addition.
- [ ] Verify independent sampler state when a Distribution is reused in separate supported runs/beam contexts; incompatible reuse fails without changing another sampler/result.
- [ ] Verify full-covariance setup updates sigmas and bounds together, including the prescribed longitudinal block and rejection of conflicting transverse/cross-block inputs.
- [ ] Check exact global particle counts, container allocation, macrocharge and total charge on one and multiple ranks; cover small/non-divisible counts and unspecified/zero NPARTDIST policy separately.
- [ ] Verify polarization initialization is preserved and ordinary GAUSS/MULTIVARIATEGAUSS, emission and multi-beam generation paths retain existing behavior.
- [ ] Test restart/reuse rejection for MATCH initialization and verify ordinary checkpoint restore neither resamples nor repositions particles.

## Follow-up extensions

After the initial transverse zero-current feature is validated:

1. Supported coupled 6D or radial–longitudinal matching, with defined longitudinal focusing/model assumptions.
2. A specified moment-dependent linearized space-charge closure, sufficiently fine matching mesh and damped covariance/map fixed-point iteration. Validate fresh-pass periodicity, mesh refinement and direct/PIC tracking comparisons.

The legacy matcher used linearized self-fields, not a PIC solve inside every matching iteration. Its zero-current singular formulas, emittance conversions and unsymmetric external/SC composition need independent review. Do not restore the old Boost/FTps dependency or silently claim second-order splitting.

## Dependencies

Build on #692 Part 1 transport infrastructure and PR #693. This matching feature remains a separate deliverable; it does not block the nonlinear map construction and analysis work in #692.



## DBA one-turn distribution validation — 2026-11-26

Local reproducible integration experiment: `~/git/dba-lattice/dba-match-1/track_matched.py`, `summarize_tracking.py`, `tracking-comparison.csv`, and `matched-one-turn-comparison.{png,pdf}`. These are separate from C++ unit tests.

The experiment uses the existing MULTIVARIATEGAUSS/EMISSIONSOURCE/BEAM pipeline with explicit SIGMA/CORR from the exported MATCH covariance; no new particle generator or production MOMENTS binding is introduced. It samples one bunch, with tiny prescribed longitudinal widths and FIELDSOLVER=NONE, and tracks one directed turn. An independent deterministic same-seed one-step run provides the same launch sample. H5 coordinates are reconstructed using the planar reference frame and drift-projected onto the fixed, field-free COF section. The TPS prediction transports the *measured same sample*, separating finite-N sampling effects from transport differences.

For 256 particles and standard transverse emittances:

| Tracking DT [s] | MPI ranks | Tracked covariance versus TPS prediction for the same sample |
|---|---:|---:|
|5e-11|1|0.02897%|
|2.5e-11|1|0.009108%|
|2.5e-11|2|0.01358%|

The comparison uses a relative Frobenius norm after whitening by the requested covariance. Particle counts and total charge are conserved. MPI sampling seeds differ per rank, so one-/two-rank ensembles are compared to their own TPS-transported launch samples rather than expected to be particlewise identical.

The fixed three-sigma latent Gaussian cutoff gives a covariance factor 0.9733369247 (about 2.6663% below the untruncated requested covariance). Finite 256-particle shape errors are about10–11% relative to that truncated model, and TPS predicts the observed finite-sample covariance oscillation. These sampling effects must not be called map-transport errors. Reducing emittances and the prescribed longitudinal momentum width separately tests finite-amplitude/off-energy contributions; the4D map is fixed-energy and does not model a general 6D longitudinal distribution. No tolerances were relaxed.

Stdout formatting follow-up pushed as [e279c1abb](https://github.com/OPALX-project/OPALX/commit/e279c1abb1631ae1eeb72a0dd77e207d9c619e86): covariance displays six significant digits and entries with absolute value below double epsilon as zero. Numerical data/JSON remain full precision; 177/177 unit tests and Doxygen pass.

## Proposed next interface: MOMENTS reference

User proposes the following distribution interface after this validation:

```text
DIST: DISTRIBUTION, TYPE=MULTIVARIATEGAUSS, NPARTDIST=256,
    MOMENTS=matched, SIGMAZ=..., SIGMAPZ=...;
```

`MOMENTS` would resolve a successful named MATCH snapshot at the actual beam/source sampler setup, supply transverse moments and the reference launch, and combine them with explicitly prescribed longitudinal data. Reject conflicting transverse SIGMA/CORR inputs; validate any separately supplied INITIALORBIT against MATCH, avoid double placement/momentum addition, and retain independent per-source sampler state. This is still a transverse match of exactly one bunch in a static magnetic RING. The attribute is proposed, not implemented; the generation restrictions and source/sampler tests above remain required.
