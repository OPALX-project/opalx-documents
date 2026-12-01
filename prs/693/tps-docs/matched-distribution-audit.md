# Legacy matched distributions and OPALX gaps {#tps_matched_distribution_audit}

Source audit, 2026-11-24. Current OPALX is PR #693 at
`d7ed5ed2ec9491923bc8e6feb4170a5b750ea0b8`. This report proposes no runtime changes.
The matched-distribution feature is absent from the current input/sampler pipeline;
its implementation is separate from the completed linear TPS migration.

## Legacy source and entry point

The complete path exists in the history of `/Users/adelmann/git/old-opal/opalx`
at `7c0e7a1520fe7bc2bd33ecacd9922fbd94626a26` (2023-03-22). Commit
`043ed743a` (2023-05-26) removed its Distribution wiring. Looking only immediately
before the later mini-version commit finds orphaned helper classes, not the full
feature. Audited source copies are under `/tmp/opalx-matched-audit/legacy`.

Key legacy sources, pinned to the complete revision:

- [Distribution entry and sampler](https://github.com/OPALX-project/OPALX/blob/7c0e7a1520fe7bc2bd33ecacd9922fbd94626a26/src/Distribution/Distribution.cpp#L1162): `createMatchedGaussDistribution` and `generateMatchedGauss`.
- [SigmaGenerator](https://github.com/OPALX-project/OPALX/blob/7c0e7a1520fe7bc2bd33ecacd9922fbd94626a26/src/Distribution/SigmaGenerator.cpp): initialization, space-charge-dependent map iteration, decoupling and covariance updates.
- [MapGenerator](https://github.com/OPALX-project/OPALX/blob/7c0e7a1520fe7bc2bd33ecacd9922fbd94626a26/src/Distribution/MapGenerator.h#L136): Hamiltonian maps and ordered external/space-charge products.
- [RealDiracMatrix](https://github.com/OPALX-project/OPALX/blob/7c0e7a1520fe7bc2bd33ecacd9922fbd94626a26/src/Distribution/RealDiracMatrix.cpp): specialized coupled-block and covariance decoupling.

The old input spelling was `DISTRIBUTION, TYPE=GAUSSMATCHED`; its internal enum
was `MATCHEDGAUSS`. The local legacy regression deck
`regression-tests/RegressionTests/RingCyclotronMatched/RingCyclotronMatched.in`
uses 200 MeV protons, 2.2 mA, 720 steps, a cyclotron field map and EX/EY/ET inputs.
It is a useful later regression reference, not a current OPALX-compatible deck.

The old entry point requires exactly one Cyclotron in LINE, reads emittances,
current, energy, integration/iteration controls and sector settings, and invokes
SigmaGenerator. On success it samples particles and mutates the Cyclotron RINIT
and PRINIT. Those element mutations should be replaced by the existing explicit
COF/INITIALORBIT handoff when designing the OPALX feature.

## What the old calculation actually does

1. Find an external-field closed orbit with ClosedOrbitFinder; collect local
   bending, field-index and path-length information at angular integration steps.
2. Construct a coupled 6D covariance guess using an analytic cyclotron model.
3. Build external quadratic-Hamiltonian maps and linear space-charge maps. The
   latter depend on current, RF frequency/harmonic, energy and local beam sizes.
4. Compose a turn/sector matrix, decouple its radial–longitudinal block, and
   construct a new covariance from the specified emittance weights.
5. Propagate covariances along the mesh, recompute the space-charge maps and
   iterate with 0.5 under-relaxation until the covariance-change norm meets the
   requested tolerance or the iteration budget is exhausted.
6. Transform Gaussian draws to the converged covariance, convert momentum units
   and coordinate ordering, and place the bunch on the orbit.

For centered second moments, the required transport and matching conditions are

\f[ \Sigma_{j+1}=M_j\Sigma_j M_j^T,\qquad
    \Sigma_0=M_{\mathrm{turn}}\Sigma_0 M_{\mathrm{turn}}^T. \f]

At finite current this becomes a self-consistent problem: the space-charge map
and thus M depend on the covariance profile itself. The model uses linearized
self-fields, not a self-consistent PIC solve at every matching iteration.
MapGenerator extracts only the linear terms after ExpMap of a quadratic
Hamiltonian. Reproducing this feature therefore does not require arbitrary-order
nonlinear DA tracking or the whole nonlinear normal-form package.

The legacy segment product is `M_sc * M_external`, repeated in path order. It is
not a symmetric half/full/half split. Matching resolution and any new split policy
must be validated explicitly rather than inheriting a second-order claim.

## Existing OPALX foundations and missing pieces

| Capability | Present now | Still required |
| --- | --- | --- |
| Reference orbit | COF and named INITIALORBIT handoff | Connect the chosen orbit, reference chart and covariance result consistently; verify closure before periodic optics. |
| External transport | Complete first-order 6D TPS pass, overlap/field-tail handling | Request a sufficiently fine matching mesh and close the periodic chart explicitly. Existing maps are split by owner boundaries, not every SC/envelope integration step. |
| Spectral analysis | LAPACK-based 4D transverse COF eigenanalysis | Covariance/emittance normalization; general 6D or supported radial–longitudinal coupled analysis for the legacy finite-current problem. |
| Covariance matching | Dense TPS/Kokkos products and solves | Matched-covariance solver, mode/emittance policy, covariance propagation, periodicity/stability/positivity checks and result diagnostics. |
| Finite-current equilibrium | Existing PIC tracking infrastructure | A defined moment-dependent SC model, local SC maps and an outer covariance/map iteration. PIC tracking alone does not provide this matching algorithm. |
| Particle sampling | MultiVariateGaussian accepts a full covariance and applies a device Cholesky transform | Map-to-sampler coordinate/unit conversion, covariance validation and an explicit truncation policy. |
| Input/workflow | GAUSS/MULTIVARIATEGAUSS, COF and INITIALORBIT | Matched-result ownership and an explicit command/distribution handoff, input validation, MPI result sharing and cache invalidation. |

A named INITIALORBIT result carries the launch pose/reference, not a matched
covariance or normalized mode basis. The new workflow needs an explicit optics/
matching result (or a fresh call into the same map provider) with the covariance,
chart, emittance/current conventions and convergence status. Validate its lattice,
species, energy and reference before sampling; an orbit name alone is insufficient.

### The old and new four-dimensional blocks differ

Legacy SigmaGenerator's `reduce` selects indices (0,1,4,5): radial position and
momentum coupled to longitudinal position and momentum deviation. The vertical
pair (2,3) is treated separately. It is not a fully general three-plane matcher.

Current `LinearMapEigenAnalysis` instead analyzes transverse (x,px,y,py) at fixed
momentum. Its eigenvectors are for the numerically scaled matrix S^-1 M S; they
are not an emittance-normalized basis and have no physical plane labels. A tune
result alone cannot supply the legacy radial–longitudinal matched covariance.

For a supported canonical stable map, a possible construction is

\f[ \Sigma=N\,\mathrm{diag}(\varepsilon_1,\varepsilon_1,
       \varepsilon_2,\varepsilon_2,\ldots)N^T,\qquad N^T J N=J. \f]

N requires mode normalization, conjugate-pair/orientation checks and a mode-weight
policy. Projected emittances and mode emittances differ in a coupled lattice.
Mechanical charts must not simply be relabelled canonical; define a validated
canonical conversion or the appropriate noncanonical symplectic form first.
No silent map symplectification or projection of unstable eigenvalues is proposed.

### Coordinate and sampling adapter

Legacy map coordinates are ordered (x,px,z,pz,l,delta), with z vertical and l
longitudinal. Its particle sampler explicitly swaps longitudinal/vertical roles
and multiplies normalized momentum-like deviations by beta*gamma. Current 6D TPS
coordinates are mechanical slopes (x,xprime,y,yprime,zeta,delta), with zeta defined
through section arrival time. The OPALX sampler expects instantaneous interleaved
(Rx,Px,Ry,Py,Rz,Pz), with momenta in p/(mc).

A local conversion with Jacobian C transports covariance as

\f[ \Sigma_{\mathrm{sample}}=C\Sigma_{\mathrm{map}}C^T. \f]

C must include coordinate ordering, physical momentum scaling, frame/reference
conventions and any section-arrival-time to common-time spatial conversion.
MapContext records metadata; it does not perform these conversions. INITIALORBIT
already supplies rigid placement and the reference launch, but not matching.

Current MultiVariateGaussian has a full-covariance constructor, covariance setter,
Cholesky factorization and MPI-aware Kokkos sampling. A replacement random-number
engine is unnecessary. Its current Cholesky routine has no explicit symmetry,
positive-definiteness or nonfinite-factor rejection. Validate covariance before
sampling; zero-emittance/semidefinite cases need an explicit supported policy.

The old matched sampler makes untruncated Gaussian draws. The current sampler
uses bounded normal sampling. Finite cutoffs change sampled second moments, so
feeding the target covariance into the sampler does not alone prove matching.
Define whether requested emittances describe the untruncated model or the actual
sampled bunch, and test full covariance after truncation and mean adjustment.

## Legacy assumptions to review rather than copy

- The SC coefficients use an analytic beam-size closure from diagonal moments;
  this is not the full PIC field solver and does not automatically retain all
  possible tilted/coupled density effects. Specify model, bunch charge/current,
  frequency and boundary assumptions.
- The initial guess uses spherical/isochronous approximations and expressions
  containing 1/K and 1/omega. Its zero-current limit needs a separate treatment.
- Emittance labels and code conversions need reconciliation: the wrapper converts
  EX/EY/ET to millimetre/milliradian units, while SigmaGenerator multiplies by pi
  and beta*gamma at FMLOWE, then divides by beta*gamma at the matching energy.
  Define normalized/geometric, projected/mode and pi conventions explicitly.
- Iteration convergence uses a covariance-change Frobenius norm after multiplying
  entries by 1e6. `isEigenEllipse` implements a one-turn covariance check but is
  not called by the matching loop. A new solver should verify periodicity on a
  fresh final pass as well as convergence of the SC/covariance iteration.
- Existing abs/fabs safeguards in square roots and beam-size formulas are not a
  substitute for physical stability and covariance-positivity checks.

## Smallest useful implementation sequence

1. Add a host matched-covariance service for the stable transverse 4D case, with
   explicit chart and mode-emittance conventions, independent of input parsing
   and sampling. Use existing TPS maps/LAPACK, with normalization added as a
   separate optics operation. Field-free canonical examples are the simplest
   first tests; finite-field cyclotron sections require a validated convention.
2. Adapt its covariance to MultiVariateGaussian and INITIALORBIT. Use prescribed
   longitudinal data initially; this is a transverse match, not a full 6D matched
   bunch. A drift/neutral longitudinal block generally cannot support a finite
   positive-definite periodic covariance with nonzero longitudinal emittance.
3. Add dense reference/matching-grid maps and the required 6D or supported coupled
   radial–longitudinal normalization. Specify which coupled models are supported.
4. Add the moment-dependent SC closure and damped fixed-point iteration, with
   step/model refinement and independent periodicity checks. Validate the sampled
   bunch using direct OPALX/PIC tracking before enabling map-based SC tracking.

A host moment matcher can precede GPU batch map tracking and the Part 3 particle
split-operator implementation. Reuse the old algorithm as a physics/reference
source, not as a request to restore Boost/FTps or the cyclotron-only API.

## Required validation and audit limits

New tests should cover known periodic Twiss covariances, coupled transformed
rotations, prescribed mode emittances, chart scaling/conversion, unstable and
marginal maps, singular/indefinite covariances, scalar reference momentum changes,
and statistical full-covariance recovery after sampling. Finite-current tests
need independent envelope/SC examples, fresh periodicity checks, initial-guess
sensitivity, longitudinal-grid refinement and direct-tracking comparison. Keep
one-rank convergence studies separate from dedicated MPI sampling/result tests.

This audit reads the legacy code; it does not build or execute the removed
matcher, implement a new matcher or claim a matched-bunch validation. Existing
COF, spectral, 6D algebra and correlated-sampling unit tests are the reusable
building-block checks; their current run is recorded in HANDOFF-TPS.md.
