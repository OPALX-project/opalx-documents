## Objective

Add a named `MATCH` command, following the existing `COF` command/result pattern, to compute a periodic beam covariance around a closed orbit before generating particles. Implement this separately from #692 and PR #693.

COF supplies the reference orbit; MATCH supplies the matched second moments and their conventions; DISTRIBUTION samples the result. For linear transport the matching condition is

`Sigma = M_turn * Sigma * transpose(M_turn)`.

The user must prescribe emittances: the map alone does not determine the beam size. MATCH in this issue means periodic beam matching; general lattice-parameter optimization is outside this initial scope.

## Initial supported scope

**The initial implementation deals with exactly one bunch in a RING.** It targets periodic equilibrium around a named COF orbit in a static magnetic ring. Multi-bunch injection, multiple beams, cathode emission and transfer-line matching are outside this first implementation. Implement this feature separately from the TPS migration in #692 / PR #693.

- Stable, zero-current transverse 4D matching, with explicit mode-emittance conventions.
- Prescribed longitudinal distribution, clearly reported as a transverse match rather than a fully matched 6D bunch.
- Reuse first-order TPS transport, the existing LAPACK backend, named COF results and the existing full-covariance MultiVariateGaussian sampler.
- Perform map construction and matching on the host. Reuse device sampling; GPU map tracking is not a prerequisite.

A static magnetic ring does not generally provide longitudinal focusing. Do not assume a positive-definite periodic 6D covariance exists. The old OPAL cyclotron matcher couples radial and longitudinal coordinates and cannot be reproduced by the current transverse 4D eigenanalysis alone.

## Command and result design

Illustrative syntax only; finalize attribute names and units during implementation:

```text
orbit: COF, LINE=ring, BEAM=beam, ...;
matched: MATCH, ORBIT=orbit, DIMENSION=4,
    SPACECHARGE=FALSE, MODEEMITTANCES={eps1, eps2},
    OUTPUT="matched.json";
bunch: DISTRIBUTION, TYPE=MULTIVARIATEGAUSS, MATCH=matched, ...;
```

- [ ] Implement a numerical matched-covariance service independently of command parsing and sampling.
- [ ] Establish a validated canonical conversion or the appropriate noncanonical symplectic form before normalizing eigenmodes. Mechanical momenta/slopes must not simply be relabelled canonical.
- [ ] Define mode ordering, eigenvector normalization, emittance units, geometric/normalized and pi conventions, and the policy for degenerate or marginal modes.
- [ ] Add a named command with an independent successful result snapshot and optional JSON diagnostics. Clear previous results before execution; failed solves must not expose stale results.
- [ ] Retain the covariance, normalized mode basis, reference orbit/section, coordinate and momentum conventions, emittances, lattice/configuration identity, and stability/positivity/periodicity diagnostics.
- [ ] Reject incompatible result reuse after changes to the lattice, beam species/energy or reference chart; define MPI result ownership/sharing.
- [ ] Reuse `TYPE=MULTIVARIATEGAUSS` with a new `MATCH` result reference; MATCH supplies the transverse covariance instead of manual transverse sigmas/correlations. Accept prescribed longitudinal inputs for the initial 4D match; reject competing transverse inputs and unsupported transverse–longitudinal correlations. Do not introduce a `GAUSSMATCHED` distribution type; existing independent-coordinate GAUSS behavior remains unchanged.
- [ ] Connect the result to DISTRIBUTION and TRACK through the existing beam/source pipeline. For the supported single-bunch RING case, inherit the reference launch from MATCH; validate any separately specified INITIALORBIT instead of allowing inconsistent selections. Avoid implicit element mutations.

## Distribution, emission and beam integration audit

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

- [ ] Analytic uncoupled periodic Twiss covariance and coupled transformed-rotation tests recover prescribed mode emittances.
- [ ] Verify covariance periodicity on an independent final transport pass with scale-aware documented tolerances.
- [ ] Cover unstable, marginal and unsupported degenerate maps; invalid emittances and nonfinite/indefinite covariances; mismatched or stale named results.
- [ ] Test coordinate/unit conversions, reference momentum changes and orbit placement.
- [ ] Recover the full sampled covariance statistically, including the selected cutoff/mean-adjustment policy, on one and multiple MPI ranks.
- [ ] Add a reproducible OPALX ring example with direct-tracking checks and integration/finite-difference refinement. Separate linear-model matching error from finite-amplitude nonlinear evolution.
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



