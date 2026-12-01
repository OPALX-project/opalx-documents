## Objective

Add a named `MATCH` command, following the existing `COF` command/result pattern, to compute a periodic beam covariance around a closed orbit before generating particles. Implement this separately from #692 and PR #693.

COF supplies the reference orbit; MATCH supplies the matched second moments and their conventions; DISTRIBUTION samples the result. For linear transport the matching condition is

`Sigma = M_turn * Sigma * transpose(M_turn)`.

The user must prescribe emittances: the map alone does not determine the beam size. MATCH in this issue means periodic beam matching; general lattice-parameter optimization is outside this initial scope.

## Initial supported scope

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
- [ ] Reuse `TYPE=MULTIVARIATEGAUSS` with a new `MATCH` result reference; MATCH supplies the covariance instead of manual sigmas/correlations. Reject explicitly supplied conflicting inputs. Do not introduce a `GAUSSMATCHED` distribution type; existing independent-coordinate GAUSS behavior remains unchanged.
- [ ] Connect the result to DISTRIBUTION and TRACK. Inherit the reference launch from MATCH; validate any separately specified INITIALORBIT instead of allowing inconsistent selections. Avoid implicit element mutations.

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

## Follow-up extensions

After the initial transverse zero-current feature is validated:

1. Supported coupled 6D or radial–longitudinal matching, with defined longitudinal focusing/model assumptions.
2. A specified moment-dependent linearized space-charge closure, sufficiently fine matching mesh and damped covariance/map fixed-point iteration. Validate fresh-pass periodicity, mesh refinement and direct/PIC tracking comparisons.

The legacy matcher used linearized self-fields, not a PIC solve inside every matching iteration. Its zero-current singular formulas, emittance conversions and unsymmetric external/SC composition need independent review. Do not restore the old Boost/FTps dependency or silently claim second-order splitting.

## Dependencies

Build on #692 Part 1 transport infrastructure and PR #693. This matching feature remains a separate deliverable; it does not block the nonlinear map construction and analysis work in #692.


