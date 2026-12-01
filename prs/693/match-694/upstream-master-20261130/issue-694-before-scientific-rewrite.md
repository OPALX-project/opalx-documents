## Objective

Add a named `MATCH` command, following `COF`, to compute a periodic beam covariance before generating particles. COF supplies the reference orbit; MATCH supplies the matched second moments; DISTRIBUTION samples the result through the existing BEAM/source pipeline. For the linear model, `Sigma = M_turn * Sigma * transpose(M_turn)`. The user prescribes mode emittances.

## Implementation status — 2026-11-30

**Zero-current transverse MATCH, MATCH-based distribution initialization, analytic 3D RMS tensors, 6D coordinate/TPS-kick adapters, the host NS-controlled Strang transport engine, stable 6D canonical mode analysis/normalization, an uncoupled transverse fixed-current KV outer iteration, and the end-to-end COF → KV MATCH → KV distribution → native one-turn tracking workflow are implemented and pushed** on [`694-add-named-match-command-part1`](https://github.com/OPALX-project/OPALX/tree/694-add-named-match-command-part1).

- Upstream master merged: [5b386eb0ad](https://github.com/OPALX-project/OPALX/commit/5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0), including master [89288ced69](https://github.com/OPALX-project/OPALX/commit/89288ced694b96d0f50e71c69469f49ae57264e3). Master COF protections take precedence; MATCH snapshot interfaces are retained.
- Named MATCH / typed COF optics: [6e6ce12dd65f](https://github.com/OPALX-project/OPALX/commit/6e6ce12dd65f74dfc798b16e973b197add50cdf1).
- Six-significant-digit matrix display: [e279c1abb163](https://github.com/OPALX-project/OPALX/commit/e279c1abb1631ae1eeb72a0dd77e207d9c619e86). Entries with absolute value below double epsilon display as zero; calculations and JSON retain full precision.
- Latest TPS review fixes merged: [eabe36ea9](https://github.com/OPALX-project/OPALX/commit/eabe36ea9865d013c0e569e796b1b8d5b41eb960), incorporating PR #693 through [8c30b1066](https://github.com/OPALX-project/OPALX/commit/8c30b1066514e6699ade102f682a9c0ef5021357): consistent beamline owner/pass snapshots, stored filter precision, scalar aliasing and stream separators. Earlier TPS/algebra fixes and PR #698 prerequisites are retained.
- Distribution/source/TRACK integration: [32663868ebd9](https://github.com/OPALX-project/OPALX/commit/32663868ebd99e3bae8944b18e4f6acdcaea5f28).
- Host analytic 3D uniform-ellipsoid and Gaussian RMS tensors: [bff2b3632169](https://github.com/OPALX-project/OPALX/commit/bff2b3632169f566351ec1b3382b5bb97f28be6c). This is the finite-bunch field-tensor foundation used by the coordinate/kick and NS stages below. Transverse coasting KV command/sampling/tracking is now available; finite-bunch 6D matching/tracking remains pending.

- 6D coordinate adapters and TPS space-charge kicks: [72eabc58fac3](https://github.com/OPALX-project/OPALX/commit/72eabc58fac372fa3fb976963df39c31989361dc). Provides host coordinate/covariance conversions and individual analytic RMS kicks.
- NS-controlled Strang transport with actual external half-maps and midpoint density: [d9762b332c8d](https://github.com/OPALX-project/OPALX/commit/d9762b332c8d4d921dfd70c2737fcca2863ef0ed). The host single-pass engine is complete and is now reused by transverse coasting KV MATCH. Finite-bunch 6D periodic matching and its command/particle adapter remain pending.

- Stable 6D canonical mode analysis and covariance normalization: [d5d49543bf8f](https://github.com/OPALX-project/OPALX/commit/d5d49543bf8fcf392395543997d4173050b4dab3). Host spectrum/normal-mode analysis, three-action invariant covariances, Williamson normalization and explicit mode tracking are available. The finite-bunch 6D periodic-boundary/longitudinal-constraint policy, corresponding self-consistent covariance solver and MATCH command integration remain pending.

- Cyclotron field-map grid-event refinement and regression tests: [df8c55c790cf](https://github.com/OPALX-project/OPALX/commit/df8c55c790cf76685f69b14dab16567ddc9433c6). Host RK4/DOP853 rays now resolve internal bilinear interpolation-cell crossings; the native 72 MeV zero-current COF → MATCH check succeeds with unchanged acceptance thresholds.

- Stable correlated-covariance transport and native DBA KV kick/NS comparison: [cf5344e8b3d3](https://github.com/OPALX-project/OPALX/commit/cf5344e8b3d35edc4a90a04293c13d9cedf5c231). General Cholesky/Gram covariance propagation, explicit RMS density normalization and independent C++/MPI regressions are validated; latest full-suite results are below. The finite-current coasting KV command and tracking workflow is now implemented below; finite-bunch 6D matching remains pending.

- Transverse fixed-current coasting-KV outer iteration: [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9). Reuses the linear covariance solve and actual external half-maps, preserves plane emittances and verifies a fresh periodic pass. Independent DBA/KV and one/two-rank regressions pass. The command/distribution/tracking integration below now consumes this host solver; finite-bunch 6D matching remains separate.

- End-to-end transverse coasting KV MATCH, distribution and native tracking: [27a4f6d1a862](https://github.com/OPALX-project/OPALX/commit/27a4f6d1a862d4d6ba4c33644d54262aeed897b6). Latest validation is recorded below.

**The initial implementation deals with exactly one fresh bunch, one beam and one source in a static magnetic RING.** It supports the original transverse zero-current match and an uncoupled transverse fixed-current coasting KV match, with separately prescribed initial longitudinal widths. The KV result is a self-consistent transverse coasting equilibrium, not a longitudinal/finite-bunch 6D or cyclotron radial–longitudinal equilibrium. The issue remains open for the acceptance hardening and follow-up work below.

### Completed implementation

- [x] Independent, typed COF optics snapshots identifying each successful COF execution; MATCH consumes them without parsing JSON or repeating the orbit solve.
- [x] Host TPS/LAPACK transverse covariance, local mechanical-to-canonical tangent conversion, defined normalized RMS mode-emittance units and ordering, and symplectic/SPD/periodicity checks.
- [x] Named result lookup, independent snapshots, diagnostics and optional atomic version-1 `opalx.transverse_match` JSON.
- [x] `DISTRIBUTION, TYPE=MULTIVARIATEGAUSS, MOMENTS=matched` through the existing BEAM → source list → EMISSIONSOURCE → Distribution → per-source sampler chain.
- [x] Deferred name resolution, allowing DISTRIBUTION to precede MATCH; resolve the successful result against the actual beam/source at TRACK setup.
- [x] Retain explicit positive `SIGMAZ` and `SIGMAPZ`; overwrite transverse SIGMA inputs and **all user correlation inputs**. The earlier proposal to reject conflicting transverse inputs is superseded by this agreed override policy.
- [x] Section-to-common-time covariance conversion including reference rotation, section arrival and magnetic force; finite/symmetric/SPD validation before sampling.
- [x] Inherit the reference launch from MATCH and validate any separately supplied INITIALORBIT against the same COF execution, avoiding double reference placement/momentum addition.
- [x] Keep resolved covariance/launch snapshots out of shared Distribution target state; keep the source-aware sampler and coherent covariance/sigma/bounds setup.
- [x] Compensate latent Gaussian cutoff variance on the MOMENTS path so requested moments describe the sampled **population**. Ordinary sampling retains its existing cutoff convention and RNG.
- [x] Validate the initial single-bunch RING restrictions before output/container allocation and sampling; permit one RUN per MOMENTS TRACK.
- [x] Doxygen mathematics and C++ numerical/parser/sampler regression coverage, including MPI. User Guide changes are prepared and rendered in the separate local manual checkout; manual publication is still separate from this source branch.

- [x] Cyclotron-map radial/angular interpolation-cell event refinement through the existing host ray subdivision mechanism, with independent fine-RK4, finite-difference, reverse-transport, bitwise compatibility and one/two-rank regression checks.

### Analytic 3D tensor foundation — implemented

- [x] Host `analytic3d::evaluateRestFrameTensor(profile, covariance, totalCharge, settings)` under `src/SpaceCharge/Analytic3D/FieldTensor.h/.cpp`.
- [x] Uniform spatial ellipsoid with semiaxes `sqrt(5)*sigma_i`; Gaussian **RMS-equivalent** electric-field gradient, not its stronger core gradient. Neither model specifies a 6D particle sampler.
- [x] Signed physical bunch charge [C], centered SPD **rest-frame** spatial covariance [m²], full symmetric gradient [V/m²], including rotated x-z/y-z coupling.
- [x] Kokkos fixed arrays, existing LAPACKE principal axes, scale-normalized adaptive Gauss-Kronrod quadrature, componentwise absolute quadrature error estimates and work counters. Default relative integration target is `1e-10` per principal coefficient.
- [x] Input/SPD/profile/tolerance checks, explicit quadrature-exhaustion and unrepresentable-result failures; zero charge validates inputs and returns exact zeros without quadrature.
- [x] Doxygen equations, units, normalization, assumptions and tests. The Gaussian identity `A_RMS(C) = A_core(2*C) = A_core(C)/(2*sqrt(2))` and the uniform-spatial-ellipsoid/classical-KV distinction are documented.

The tensor evaluator supplies host free-space rest-frame RMS gradients. Its coordinate and TPS-kick adapters are now implemented as described below. The new host NS transport engine uses these tensors. Legacy PIC behavior is unchanged. The transverse coasting KV MATCH attributes and analytic tracking backend are implemented below; a finite-bunch 6D periodic solver and particle adapter remain pending. **Overlapping-element scheduling is explicitly deferred.** Error estimates cover quadrature, not covariance/eigensolver/coordinate roundoff or model error; ill-conditioned supplied covariances can amplify those other errors.

### 6D coordinate conversions and TPS space-charge kicks — implemented

- [x] `SpaceChargeCoordinates` and `makeSpaceChargeKick` in `src/Algorithms/SpaceChargeMap.h/.cpp`.
- [x] Analytic tangent Jacobians/inverses and first-order TPS maps among existing section `(x,xprime,y,yprime,zeta,delta)`, common-time mechanical `(rx,ux,ry,uy,rz,uz)` and local symmetric-gauge canonical coordinates. Retain transverse reference slopes and full external E/B fields, with explicit lab-to-section rotation.
- [x] Arrival convention `zeta=-beta*c*(t-t0)` and external-force time projection, including longitudinal energy/arrival coupling. Canonical momentum uses `pi=du+(chargeE*c/(2*massEV))*(B cross r)` with all three B components; its transverse block agrees with existing MATCH normalization.
- [x] Full covariance conversion with equilibrated LAPACK SPD validation before extracting the common-time spatial density block. No assumption that longitudinal widths alone define a matched 6D equilibrium.
- [x] Factor-based symmetric covariance propagation through strongly correlated charts, retaining input symmetry/output SPD validation; general shear and native DBA regressions in [cf5344e8b3d3](https://github.com/OPALX-project/OPALX/commit/cf5344e8b3d35edc4a90a04293c13d9cedf5c231).
- [x] Single-reference relativistic tensor conversion: `D=I+(gamma-1)*n*n^T`, `C_rest=D*C_lab*D`, `H=D*A_rest*D/gamma`. Thin kick `du += h*chargeE/(beta*massEV)*H*r`, with h [m], species rest energy [eV] and H [V/m²]. Position is fixed; the canonical shear is symplectic. Both analytic profiles reuse the completed tensor evaluator.
- [x] TPS chart parameters include species rest energy and canonical kappa*B gauge components, so incompatible normalization/gauges cannot compose silently. Existing segment charts are shared exactly; generic parameter validation has dedicated regression checks.
- [x] Stable small slope derivatives near tangent sections and logarithmic scaling of final kick coefficients, with explicit unrepresentable-result failures. Zero force/path returns exact identity; signed path supports inverse checks. The new adapter requires a positive nongrazing crossing `n_s>1e-12`, tied to TPS frame accuracy; existing tracker/map tolerances are unchanged.
- [x] Source Doxygen equations/units/assumptions, required header installation and regression fixtures on one and two MPI ranks.

These local tangent-coordinate adapters and frozen-density kicks now underpin the host NS transport engine below. A completed 6D periodic space-charge MATCH command, parser attributes and particle algorithm remain pending. **Overlapping elements remain deferred.**

### NS-controlled Strang transport — host engine implemented

- [x] Immutable `SpaceChargeTransportPlan` and single-pass `transportSpaceCharge` in `src/Algorithms/SpaceChargeTransport.h/.cpp`.
- [x] Positive `settings.ns` gives NS kicks per retained isolated nominal-body or ownerless drift interval; h=L/NS. Clipped bodies/recurrences are separate retained intervals. `maximumSlices` is an explicit resource limit. NS is independent of external DT, finite differences/Richardson levels and tensor quadrature.
- [x] Actual entrance/midpoint/exit stations from external reference tracking and tracked path bisection. Preserve actual localized positions, times, momentum, path and compensated low parts; retain recorded pass endpoints/joins. No interpolated states or matrix square roots.
- [x] Calculate both external half-maps independently with the existing finite-difference/Richardson ray builder. Convert through explicit canonical chart bridges and cache the external maps/frames/fields for reuse.
- [x] At every slice, compute `Sigma_mid=M_left*Sigma_in*transpose(M_left)`, recompute the 3D rest-frame density/tensor from the full covariance, apply a full h kick, then the actual right half-map. Longitudinal widths evolve. Positions stay fixed during the momentum kick, so no implicit density iteration is needed inside that subflow.
- [x] Compose the single-particle polynomial in column-vector order `M_right*K* M_left`, and retain per-slice covariance/tensor diagnostics. The polynomial is frozen along **this covariance trajectory**; it is not the Jacobian of the nonlinear covariance update or a map for arbitrary other distributions.
- [x] Compensated physical slice lengths and exact-once coverage, including ownerless drift intervals. Validate source availability/contiguity/integration method, NS/DT, resource limits, provenance, numerical SPD and path resolution. No element-map attachments or partial results are published on failure.
- [x] Opt-in isolated-field sampling in the new path rejects observed nominal/support overlaps and RF at reference/shadow evaluation sites. Legacy field summation remains the default. Existing integration/localization tolerances are unchanged.
- [x] Doxygen mathematics/units/assumptions and 10 C++ regression cases on one and two ranks, including independent moment-ODE NS convergence for both models in drift and varying external fields.

- [x] Native DBA cell comparison with independent coasting-KV optics/envelopes: correct uniform-ellipsoid/Gaussian RMS normalization, actual-half-map NS convergence, finite-length scan and exact MPI agreement in [cf5344e8b3d3](https://github.com/OPALX-project/OPALX/commit/cf5344e8b3d35edc4a90a04293c13d9cedf5c231).

**Overlapping elements remain deferred.** Their observed presence is rejected; geometric detection remains sampled and depends on existing tracker resolution. Plans are snapshots: rebuild after lattice/species/reference changes. This module is the host single-pass NS/Strang building block. The transverse coasting KV solver and command below now reuse its actual half-maps; finite-bunch 6D periodic matching is still separate.

### Stable 6D modes and normalization — host module implemented

- [x] `opalx::maps::modes6d` in `src/Algorithms/CanonicalModes6D.h/.cpp`, using the existing real double LAPACK dependency. Matrix analysis is host-only; the TPS adapter uses the established serialized host/Kokkos lifecycle.
- [x] Three separated stable conjugate pairs with explicit diagnostics for non-symplectic matrices, growing/non-unit-circle spectra, marginal integer/half-integer modes, phase degeneracy and ill-conditioned bases. Rejected results expose no partial normalized basis. Repeated semisimple modes are conservatively unsupported, not classified as proof of physical instability.
- [x] Real canonical basis `S^T*J*S=J`, including both Krein signs, and invariant covariance `Sigma=S*diag(eps1,eps1,eps2,eps2,eps3,eps3)*S^T`. Require three positive normalized RMS mode emittances [m], without pi, with SPD/periodicity checks. Positions are [m], canonical momenta are species `p/(mc)`.
- [x] Numerical coordinate scales carry `D^T*J*D`, rather than assuming scaling is symplectic. Eigenpair residual, packed eigenbasis conditioning, relative symplectic cancellation and normalized-basis diagnostics are explicit; no eigenvalue snapping or symplectification.
- [x] Cholesky/real skew-Schur Williamson decomposition and restoration of prescribed eigenemittances. Covariances receive equilibrated symmetry/SPD and reconstruction checks. Equal eigenemittances are supported with a nonunique basis; Williamson's sorted action order is not a physical plane/mode label.
- [x] Explicit phase-independent 2D-subspace matching against a reference, testing all six assignments. Reject inadequate overlap, ambiguous assignments and Krein-sign changes instead of silently swapping prescribed actions when principal phases reorder.
- [x] First-order origin-preserving canonical TPS adapter with exact input/output chart equality, explicit interleaved canonical pairs and coordinate units. Remove local chart scales once; reject time/reference/species/gauge mismatches. The caller must establish periodic boundary identification explicitly.
- [x] Doxygen equations/units/numerical policies and 17 C++ regression cases on one and two MPI ranks, including a deterministic 24-case coupled-map/covariance sweep and both existing analytic space-charge kick profiles.

This is spectral stability of the **frozen particle map**, not collective envelope stability of the nonlinear covariance update. Principal phases do not select full tune branches or horizontal/vertical/longitudinal labels. MATCH now supports transverse zero-current and coasting KV results with two emittances and separately prescribed longitudinal widths; this module alone does not establish a periodic 6D equilibrium. For finite-bunch 6D matching, periodic orbit/time/frame/gauge identification, the longitudinal constraint, self-consistent iteration and command/particle integration remain pending. **Overlapping elements remain deferred.**

### Transverse fixed-current KV outer iteration — host solver implemented

Implemented and pushed in [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9), included in PR #699.

- [x] `TransverseKvMatcher` host snapshot built from the existing isolated-field `SpaceChargeTransportPlan`, reusing actual external half-maps and physical slice lengths without retracing rays during the density iteration.
- [x] Direct uncoupled 4D coasting-KV transport at fixed current and reference energy. Extract the fixed-delta, fixed-arrival transverse blocks from the **section-slope drafts** and convert momenta to canonical p/(mc). Cropping the full common-time canonical 6D map would impose a different longitudinal gauge constraint and is avoided.
- [x] Recompute RMS widths at each actual midpoint and apply TPS shears using `K=2*I/(I_A*U^3)`, `Sx=K/[2*X*(X+Y)]`, `Sy=K/[2*Y*(X+Y)]`, `dpi_i=h*U*S_i*q_i`. Current is a nonnegative magnitude in amperes; no arbitrary bunch length, charge conversion or longitudinal reset is introduced.
- [x] `MatchedCovariance::computeCanonical()` reuses the existing linear spectrum, symplectic normalization, SPD and periodicity calculation. The COF entry retains its reference conversion and energy validation. An equivalence regression checks the shared linear calculation.
- [x] Zero-current or optional SPD shape seed; damped Twiss beta/alpha updates preserve prescribed normalized RMS x/y emittances [m], without pi. Plane labels survive reversal of positive-imaginary eigenphase ordering.
- [x] Both nonlinear period residual and frozen-map update residual must pass, followed by a fresh transport and inner solve. Defaults: damping 0.5, maximum 128 iterations, residual ceilings 1e-8 in the documented diagonally scaled Frobenius metric. Iteration history/evaluation counts and explicit `Converged` / `IterationLimit` / `RejectedMap` statuses are returned. Failures publish no solution and do not prove nonexistence of a match.
- [x] Doxygen equations, units, scope, source/header registration and regression coverage on one/two MPI ranks. Existing MATCH acceptance, tracker/FD settings and timeouts are unchanged.

The caller supplies a static lattice and explicitly identifies equivalent local entrance/exit coordinates, such as one verified DBA symmetry cell. Initial scope requires aligned sections, fixed reference momentum, zero normal B and uncoupled x/y motion; resolved skew coupling is rejected. Numerical convergence and stable frozen particle modes do **not** certify collective envelope stability. The existing full 3D transport is unchanged.

This completed **transverse coasting-KV host matching solver** is now connected to MATCH as described below. Finite-charge 3D/6D bunch matching, longitudinal constraints and general coupled transport remain pending. The initial one-bunch RING restrictions still apply. **Overlapping elements remain deferred.** The isolation guard only gained a narrow numerical-seam rule for unresolved aligned hard-edge joins; resolved overlaps still fail.


### End-to-end transverse coasting KV workflow — implemented and pushed

Implemented in [27a4f6d1a862](https://github.com/OPALX-project/OPALX/commit/27a4f6d1a862d4d6ba4c33644d54262aeed897b6), on the MATCH branch / PR #699.

- [x] Named MATCH connects the existing fixed-current outer iteration to a retained COF lattice/species/reference snapshot, using actual external half-maps. Later parser-lattice/BEAM changes do not mutate that snapshot; failed reruns invalidate results.
- [x] `SPACECHARGE=KV, CURRENT=I, EMITTANCES_N={eps_x,eps_y}, NS=n`; normalized RMS **plane** emittances [m], without pi. FDSTEP/RICHARDSON control external differentiation; MAXIT/DAMPING control the outer iteration. The original zero-current MODEEMITTANCES_N convention is preserved.
- [x] Publish only converged covariance/frozen matrix and explicit residuals in schema 2; broadcast typed results across MPI. Report folded x/y particle eigenphases, not full tune winding.
- [x] `DISTRIBUTION, TYPE=KV, MOMENTS=matched` samples a true 4D KV delta shell: whitened S3 radius 2, mapped by the covariance factor. Its spatial projection is a uniform ellipse. Retain SIGMAZ/SIGMAPZ as independent uniform longitudinal marginals; overwrite input correlations and use the section/common-time conversion. No sample whitening or exact finite-sample rescaling; default MPI streams are independent.
- [x] `FIELDSOLVER, TYPE=KV, CURRENT=I` uses the existing SpaceChargeAlgorithm configuration/factory and global live RMS moments, including empty ranks. Require one fresh KV source and the same explicit current as MATCH; density is independent of BCHARGE and longitudinal sample length.
- [x] Reuse the existing synchronized boundary controller for stateless KV. Recognize only aligned conventional exit/entrance seams within 64*epsilon*max(1,|r_lab|); resolved overlaps remain rejected and field summation is unchanged. Permit an independent chamber APERTURE for ideal HGAP=0 SBENDs; the DBA inputs use 50 mm half-apertures.

**Tracking model:** the same reference-velocity transverse coasting RMS approximation as MATCH. The existing pusher receives force-equivalent transverse E (physical transverse force divided by species charge), B=0 and no longitudinal force; these are not physical self-field diagnostics. Spin is rejected. This is not a finite-bunch/longitudinal 6D equilibrium. The boundary controller is costly at large particle counts. **Overlapping elements remain explicitly deferred.**

## Command and distribution contract

Zero-current syntax, with lattice/beam/COF settings supplied normally:

```text
orbit: COF, LINE=ring, BEAM=beam, ...;
matched: MATCH, ORBIT=orbit, MODEEMITTANCES_N={eps1, eps2},
    OUTPUT="matched.json";
```

Zero-current Gaussian distribution attributes:

```text
DIST: DISTRIBUTION, TYPE=MULTIVARIATEGAUSS, NPARTDIST=256,
    MOMENTS=matched, SIGMAZ=1e-3, SIGMAPZ=1e-4;
```

`DIST` and its beam/source chain can be defined before COF/MATCH: the forward `MOMENTS` name is resolved when TRACK starts, after MATCH succeeds. Ordinary particle RUN then consumes the source through that beam. `SIGMAZ` is in metres; `SIGMAPZ` is normalized mechanical momentum `p/(mc)`. They are initial orbit-local population RMS widths, not matched longitudinal parameters.

`MODEEMITTANCES_N` requires two positive finite normalized RMS eigenemittances in metres, without a pi multiplier. Modes are ordered by ascending phase of their positive-imaginary eigenvalues in `(0,1/2)`, not labelled horizontal/vertical. This does not select integer or oriented tune branches. Unsupported unstable, marginal or nearly degenerate cases fail explicitly.

The fixed-energy MATCH chart is `(x,ux,y,uy)`, with positions in metres and mechanical momenta in `p/(mc)`. Canonical mode normalization uses the local section magnetic field, charge and rest energy; mechanical momenta are not simply relabelled canonical. Existing numerical acceptance checks are unchanged: unit-circle band `1e-8`, scaled symplectic/periodicity/basis residual ceilings `1e-7`, reference kinetic-energy drift at most `1e-8`, and phase separations from zero/one-half/other modes greater than `1e-6` turns. Refine DT and finite differences independently; no tolerances were relaxed.

The sampling model combines the MATCH transverse covariance and an initially uncorrelated longitudinal block. Let G map orbit-local common-time deviations `(x,ux,y,uy,z,uz)` to `(section x,ux,y,uy, local z,uz)`. Then

`Sigma_sample = inverse(G) * diag(Sigma_MATCH, SIGMAZ^2, SIGMAPZ^2) * transpose(inverse(G))`.

G includes section-arrival-time and magnetic-force terms, retaining all three section magnetic-field components in the COF snapshot. The two longitudinal marginal widths are retained exactly in this linear conversion; necessary frame/arrival correlations may appear in sampler coordinates. Every supplied user correlation is replaced by this model/conversion.

For the Gaussian path, independent latent normals retain the existing three-sigma cutoff. Its variance factor is `0.9733369246625415`. MOMENTS rescales the Cholesky columns to compensate that factor, so the bounded population has the requested covariance. Finite samples fluctuate statistically: their covariance is not forced to equal MATCH exactly, and their tails are not an unbounded Gaussian.

Coasting KV example (same lattice/beam/source pipeline):

```text
matched: MATCH, ORBIT=orbit, SPACECHARGE=KV, CURRENT=1000,
    EMITTANCES_N={2e-6,7e-6}, NS=16, OUTPUT="matched.json";
DIST: DISTRIBUTION, TYPE=KV, NPARTDIST=256, MOMENTS=matched,
    SIGMAZ=1e-9, SIGMAPZ=4.9023677663749815e-6;
FS: FIELDSOLVER, TYPE=KV, CURRENT=1000;
```

## Implemented initial generation restrictions

- Exactly one fresh bunch, one BEAM/container and one EMISSIONSOURCE in the compatible static magnetic RING. No multi-bunch/multi-beam or decay/global-process setup in this path.
- `TYPE=MULTIVARIATEGAUSS` for zero-current Gaussian sampling, or `TYPE=KV` with the coasting KV MATCH/field-solver path; `EMITTED=FALSE`, source `T0=0`, `EMISSIONMODEL=NONE`, `EKIN=0`, zero source `R0/P0`, and no emission/image-plane flags.
- Explicit positive integer `NPARTDIST`, positive finite `SIGMAZ`/`SIGMAPZ`, and valid existing beam allocation/charge settings. Zero-width/semidefinite sampling is unsupported.
- Beam species, rest mass, charge, explicit energy and RING must agree with MATCH. Source count and macroparticle charge stay in the existing pipeline. Gaussian polarization handling is unchanged; the coasting KV force approximation explicitly rejects spin.
- TRACK inherits MATCH's reference state/time; `ZSTART=0`, and explicit TRACK `T0` must agree. A separate INITIALORBIT must identify the exact COF execution consumed by MATCH.
- No restart, reuse of a populated bunch, or SPECTRALTUNES initialization. One RUN per MOMENTS TRACK; ordinary non-MOMENTS setup is not given a new launch policy.

Named results are historical snapshots. Recompute COF/MATCH after lattice edits: every same-name lattice-content edit is not automatically fingerprinted. Unsupported centroid offsets, delayed injection, multiple sources and per-beam MATCH associations require separate policies/tests before relaxing these limits.

## Validation

### Latest integrated validation — upstream master merge

Published [5b386eb0ad](https://github.com/OPALX-project/OPALX/commit/5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0) merges master [89288ced69](https://github.com/OPALX-project/OPALX/commit/89288ced694b96d0f50e71c69469f49ae57264e3). **Release and Debug each pass 199/199 CTest targets, including 20 two-rank targets each.** Full-suite times: 129.26 s / 320.71 s. Focused COF/MATCH: 6/6. Seven existing conditional GTest skips remain; no CTest targets or new regressions skipped. Both incremental builds, formatting, whitespace checks and TPS Doxygen pass without warnings.

Master's COF input/atomic-output policy takes precedence; MATCH's retained snapshots/interfaces remain integrated. Regressions cover input aliases, completed CALL history, output permissions/group and failed-rerun preservation using existing orbit solves. Tolerances, timeouts and MPI launch patterns are unchanged. **CUDA/HIP/SYCL validation is pending CI; overlaps remain deferred.** [Previous portability/Debug results](https://github.com/OPALX-project/OPALX/issues/694#issuecomment-7269007609).

### Previous integrated validation — KV MATCH, distribution and native tracking

Published commit [27a4f6d1a862](https://github.com/OPALX-project/OPALX/commit/27a4f6d1a862d4d6ba4c33644d54262aeed897b6) was SHA-256 checked against all 34 validated source/build/test files before and after committing.

- **195/195 CTest targets passed**, including **18 two-rank targets**, in **73.40 s**. No CTest target skipped; seven pre-existing conditional GTest cases skipped, no new regression skipped. Release/OpenMP, Clang 21.1.8; existing launch pattern: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`.
- Regression coverage: native C++ six-cell COF/MATCH command/lifecycle and retained ownership; KV shell/spatial density/section projection/full reference momentum, capacity failure and MPI streams; coasting force normalization/rotations/empty ranks/spin rejection; numerical seams versus resolved overlaps and ideal-bend apertures. Input files are not executed inside unit tests.
- **Actual OPALX input runs outside unit_tests:** DBA COF → KV MATCH → KV distribution → one native directed turn at **0, 100 and 1000 A**, each on **one and two ranks**, with **256/256 unique particles retained, no losses and full signed charge**. COF and MATCH JSON are byte-identical across rank counts; particle samples intentionally use distinct rank streams.

| Current [A] | Ranks | Final population-scaled covariance L2 | Largest plane-emittance change from drawn initial sample [%] |
|---:|---:|---:|---:|
| 0 | 1 | 0.064554 | 0.001023 |
| 0 | 2 | 0.15245 | 0.001334 |
| 100 | 1 | 0.064382 | 0.0009693 |
| 100 | 2 | 0.15466 | 0.003616 |
| 1000 | 1 | 0.061136 | 0.005354 |
| 1000 | 2 | 0.16288 | 0.06076 |

The maximum emittance change is **0.06076% relative to the actual drawn sample**; the population targets are 2e-6/7e-6 m. Covariance errors include finite sampling and are not the outer periodic residual. These N=256 native runs are smoke/transport checks, not a high-statistics native convergence claim.

- Input-level NS=2/4/8/16/32 at 1000 A: phase-error refinement factors **3.9993–4.0062** against the independent continuous KV reference; NS=32 x/y errors **6.3735e-7 / 1.6653e-7**. Fresh periodic residuals stay about 5e-9, below the unchanged 1e-8 ceiling. These are folded MATCH particle phases on the known DBA branch, not native spectral/full tunes.
- Halving native DT from 12.5 to 6.25 ps at 1000 A/one rank gives a target-scaled final covariance difference **9.2567e-5**, with all particles retained.
- Independent **C++ sampler fixtures**, four seeds, N=256/4096/65536: RMS covariance errors decrease by factors **15.63 / 14.74** (one/two ranks), consistent with N^-1/2. These are separate from native input results.
- Native one-turn 1000 A/one-rank histograms: x/y density L2 **0.075874 / 0.13228** against exact bin-averaged KV marginals; finite-sample noise remains.
- Full build/focused TPS-optics Doxygen: **zero warnings**. Clang-format and diff checks pass. No existing acceptance tolerance or timeout changed. Local validation is CPU/OpenMP; no local CUDA/HIP or physical 6D self-field validation claimed.

Input-only examples: `~/git/rings/match-test/dba-kv`. Detailed logs/results/plots/reproduction records: `~/git/opalx-documents/prs/693/match-694/kv-command`. These external examples/documents are not part of this source commit. **Overlapping elements remain deferred; the issue stays open.**

### Previous integrated validation — transverse KV outer iteration

Published [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9) on `694-add-named-match-command-part1` / PR #699. Committed file hashes match the successful full-suite snapshot.

The input-free C++ fixture constructs a native sector-bend/drift/quadrupole DBA cell for 250 MeV electrons, with normalized RMS x/y emittances 2e-6 / 7e-6 m. It uses production actual external half-maps, DOP853 at DT=12.5 ps and one FD Richardson level. Independent hard-edge optics plus scalar KV envelope/particle-map RK4 integration supply the reference; no production matching/tensor/transport routine enters that oracle.

At fixed current **1000 A**, all tested NS values converge from the zero-current seed in **23 outer iterations**:

| NS | Fresh periodic residual | Matched covariance discrepancy from independent KV | Qx | Qy |
|---:|---:|---:|---:|---:|
| 2 | 9.58418e-9 | 3.04377e-4 | 0.663628164 | 1.651270819 |
| 4 | 9.57116e-9 | 7.59636e-5 | 0.663751105 | 1.651238939 |
| 8 | 9.56785e-9 | 1.89817e-5 | 0.663781785 | 1.651230979 |
| 16 | 9.56751e-9 | 4.74344e-6 | 0.663789451 | 1.651228989 |
| 32 | 9.56875e-9 | 1.18435e-6 | 0.663791367 | 1.651228492 |
| Independent coasting KV | — | — | 0.663792006 | 1.651228326 |

Residual/error metric: `||D^-1*(A-Sigma)*D^-1||_F/2`, `D=diag(sqrt(Sigma_ii))`; the independent reference supplies the error scaling. Q values are six times the matched cell phase on the verified DBA branch. They are transverse coasting-model tunes, not a finite-bunch 6D eigenanalysis. High electron currents are formal numerical test parameters.

- Covariance refinement ratios: **4.00688, 4.00195, 4.00166, 4.00511**; observed orders **2.00060–2.00248**, consistent with second-order NS transport. At NS=32, tune differences are **6.39e-7 horizontally / 1.66e-7 vertically**, with frozen-update residual **5.94e-9**. NS and density-iteration convergence are separate requirements.
- At **100 A, NS=16**, convergence takes **22 iterations** with fresh residual **6.13e-9**. Qx=0.7590575656550 and Qy=1.6855701037248, versus independent 0.7590578186134 / 1.6855700324740. Zero-current recovery also passes.
- **Eight new GTest regressions** cover the shared canonical linear entry, zero-current/KV agreement and NS refinement, seed/damping independence, prescribed actions, reversed plane order, ambient TPS order, invalid inputs and failure/no-result behavior, a second nonzero current, skew-coupling rejection and continued overlap rejection.
- Full covariance/Jacobian, phases, residual and iteration count agree exactly across ranks in the DBA test. C++ fixtures only; no OPAL input-file runs are added to unit tests.
- **193/193 CTest targets passed**, including **all 17 two-rank MPI targets**, in **75.02 seconds**. No CTest target skipped and no new regression skipped. Existing configured launcher: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`.
- **Seven existing conditional GTest cases skipped:** optional machine-map benchmark; two single-rank aggressive-sync cases; FFT decomposition; two pair-load-balancing configurations; P3M parallel-only coverage. **Skip-count clarification:** successful JUnit stdout is truncated at 1024 bytes, so the earlier five-case summary was incomplete. This inventory and the numerical tables come from the retained complete CTest `LastTest.log`.
- Full Release/OpenMP Clang 21.1.8 build, focused Doxygen, clang-format dry-run/Werror and diff checks passed with **zero compiler/Doxygen warnings**. All eight committed source/build/test files match the tested hashes. Original DBA inputs are unchanged. CPU/OpenMP and MPI were validated locally; no local CUDA/HIP hardware run is claimed.

The result establishes a self-consistent uncoupled transverse coasting covariance and supported frozen particle modes. Collective envelope stability, finite-bunch longitudinal/6D equilibrium and MATCH parser integration remain separate work. **Overlaps remain explicitly deferred.**

Local reproducible evidence: `~/git/opalx-documents/prs/693/match-694/transverse-kv-iteration/` (report, source hashes, complete/focused CTest logs, JUnit/inventory, comparison tables, figures and diff).


### Previous integrated validation — DBA KV comparison and covariance transport

Committed and pushed as [cf5344e8b3d3](https://github.com/OPALX-project/OPALX/commit/cf5344e8b3d35edc4a90a04293c13d9cedf5c231), included in PR #699 on `694-add-named-match-command-part1`.

**Covariance correction.** Native DBA transport exposed cancellation-induced asymmetry in direct `M*Sigma*transpose(M)` evaluation in strongly correlated bend charts: approximately 1251 machine epsilons after diagonal scaling, above the unchanged 64-epsilon covariance criterion. Reuse the equilibrated Cholesky factor `Sigma=L*transpose(L)`, calculate `W=M*L` with the existing TPS/Kokkos product, and construct the symmetric Gram product `W*transpose(W)`. Input symmetry and output SPD checks remain active. A general positive/negative-shear regression checks symmetry, representable residual variance and rejection of asymmetric input. This changes host floating-point evaluation order; force equations and physical normalization are unchanged.

**Density normalization.** For an aligned long bunch with laboratory RMS length `sigma_z`, the equivalent coasting-KV RMS current is `I_KV=3*abs(Q)*beta*c/(5*sqrt(5)*sigma_z)` for the uniform spatial ellipsoid and `I_KV=abs(Q)*beta*c/(2*sqrt(pi)*sigma_z)` for GaussianRms. These are RMS-force normalizations, not central line/peak currents. Direct kick regressions cover both profiles, both charge signs and rest-frame aspect ratios 100/1000/10000. Physical bunch charge Q stays fixed within each transport pass; full midpoint widths and correlations evolve.

**Independent DBA comparison.** A new C++ fixture constructs native sector bends, drifts and a multipole quadrupole matching one cell of the six-cell, 250 MeV electron DBA. It reads no OPAL input files or external maps. Analytic hard-edge Hill maps and independently integrated scalar KV envelopes/particle maps supply the reference. Production DOP853 reference rays (DT=12.5 ps), actual FD/Richardson external half-maps and `transportSpaceCharge` supply the comparison. NS gives 5*NS kicks and 10*NS external half-maps in this cell.

At initial equivalent KV current 1000 A and laboratory `sigma_z=0.1 m`:

| NS | Horizontal phase equivalent | Vertical phase equivalent | Scaled transverse covariance discrepancy from KV |
|---:|---:|---:|---:|
| 1 | 0.663047106 | 1.651391856 | 3.58691e-3 |
| 2 | 0.663607278 | 1.651269091 | 8.72741e-4 |
| 4 | 0.663746351 | 1.651238516 | 2.08379e-4 |
| 8 | 0.663781050 | 1.651230883 | 5.53426e-5 |
| 16 | 0.663789721 | 1.651228975 | 4.00994e-5 |
| Coasting KV reference | 0.663792006 | 1.651228326 | — |

The phase equivalents are `6*acos(trace(M_i)/2)/(2*pi)` from the two transverse blocks of a **single cell**. They recover the full-ring tunes in the periodic coasting limit. For the finite 3D bunch they are comparison diagnostics, not full 6D normal-mode tunes or a six-cell self-consistent tracking result. The high electron current is a formal numerical test parameter.

- Successive NS covariance changes, with fixed reference scaling, are `2.71492e-3`, `6.67268e-4`, `1.66219e-4`, `4.15217e-5`; refinement ratios **4.06871, 4.01439, 4.00319**, corresponding to observed orders **2.02457, 2.00518, 2.00115**. Transverse phases also show factor-four self-refinement. This validates second-order Strang transport with actual external halves and midpoint density.
- The zero-charge comparison includes analytically known sector dispersion from the nonzero `sigma_delta=1e-8` SPD embedding. Its scaled covariance discrepancy is **9.42e-10**.
- Finite-bunch differences are separate from NS error. At NS=64 and initial laboratory lengths 0.05/0.10/0.20 m, increasing Q proportionally to keep initial equivalent current fixed gives covariance discrepancies **1.55593e-4 / 4.31553e-5 / 1.19052e-5**. Longitudinal fields/evolution/correlations, small momentum spread and numerical errors remain in this comparison; increasing NS alone does not remove the 3D-to-coasting model gap. Splitting and model errors can partly cancel.

**Validation:**

- **193/193 CTest targets passed**, including **17 two-rank MPI targets**, in **75.26 s**. No CTest target was skipped. Existing conditional GTest skips remained. The earlier five-case count came from truncated JUnit output and was incomplete; see the complete-log inventory in the latest validation above. No new regression skipped.
- Three new DBA GTest cases and the general covariance-shear regression pass on one and two ranks. Full 6D covariance, composed 6D Jacobian and transverse phase estimates agree bitwise across ranks in the DBA test.
- Existing launcher/settings: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`. No new launch pattern or timeout change.
- Full Release/OpenMP build with Clang 21.1.8, focused TPS/optics Doxygen, clang-format dry-run/Werror and diff checks passed. **Zero compiler/Doxygen warnings.** Committed source hashes match the successful full-suite snapshot; original DBA inputs/maps are unchanged. CPU/OpenMP validated locally; no local CUDA/HIP hardware validation claimed.

This completes the DBA coasting-limit kick/NS regression comparison and the general covariance transport correction. A finite-current periodic 6D covariance solver, longitudinal constraint and MATCH command wiring remain pending. The initial one-bunch static magnetic RING restrictions remain in force. **Overlapping elements remain explicitly deferred; the overlap guard is unchanged.**

Local reproducible evidence: `~/git/opalx-documents/prs/693/match-694/dba-kv-tps-comparison/` (report, CTest/JUnit logs, source hashes, comparison tables, figure and complete diff).


### Previous integrated validation — cyclotron grid fix and TPS review integration

- **191/191 CTest targets passed**, including **all 16 multi-rank MPI targets**, in **78.25 seconds** on **2026-11-29**, Release/OpenMP with Clang 21.1.8. Existing configured MPI launchers were used: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -V -j 8`.
- **Five new C++ regression cases passed on one and two ranks** via `TestCyclotronMapCells` / `TestCyclotronMapCellsMPI`: interpolation endpoint conventions; radial/angular grid crossings against independently refined uniform RK4; bitwise unchanged smooth-cell/Boris stepping; finite-difference map-column accuracy; and reverse transport/rank agreement. No OPAL input files are executed by these unit tests.
- All TPS review regressions, MATCH/MOMENTS, analytic 3D tensor, coordinate/kick, NS/Strang and stable 6D mode tests are included. **7 existing conditional GTest cases skipped** (optional machine-map benchmark, two single-rank aggressive-sync cases, FFT decomposition, two pair-load-balancing cases and P3M parallel-only coverage); no new regression skipped.
- Fresh full build and TPS Doxygen passed with **zero compiler/Doxygen warnings**; formatting and diff checks passed. The published source is byte-identical to the tested snapshot. No numerical threshold was changed. CPU/OpenMP was checked locally; GPU hardware validation is not claimed.
- The local build cache had a stale Kokkos Kernels source override pointing to a deleted directory. Clearing that one override restored the normal declared dependency fetch; no project source or new dependency workaround was introduced.

### Cyclotron zero-current acceptance and native tracking

- Bilinear cyclotron field values are continuous at internal grid edges, but their derivatives need not be. Unresolved crossings gave nearby finite-difference rays different integration errors, despite tiny energy drift. RK4/DOP853 now reuse the existing event subdivision at cell crossings, including stages, midpoint and endpoint, with the existing refinement floor/limits. Field interpolation values, particle Boris stepping, support ownership and the strict overlap guard are unchanged. `interpolation_splits` records the added work.
- Native OPALX checks on **2026-11-27**, outside `unit_tests`, used the **72 MeV PSI Ring** fixture, one bunch and zero current. Original COF settings (`DT=4e-11 s`, position FD `1e-5 m`) now pass COF → MATCH on **one and two MPI ranks**, with byte-identical COF/MATCH JSON. The radial eigenvalue modulus error falls from **1.3763207e-3** to **4.3848747e-9**; scaled symplectic/periodic residuals are **6.201154e-9 / 8.562437e-9**. Existing limits remain **1e-8 / 1e-7 / 1e-7**. Independent half-DT and twice-FD checks also pass. These native checks preceded the latest TPS review merge; the source fix is unchanged, and the fresh integrated unit suite above includes both changes.
- Native `MULTIVARIATEGAUSS, MOMENTS=MATCHED` generated **4,096 particles** and completed one directed turn, preserving every ID and **1e-12 C** total charge. Prescribed launch widths were `SIGMAZ=1e-3 m`, `SIGMAPZ=1e-5 p/(mc)`. This remains **transverse 4D zero-current matching**; final common-time moving-frame output is not directly the fixed-section covariance, and longitudinal/radial–longitudinal/6D equilibrium is not established.
- Resolving cell crossings adds host work: COF+MATCH took approximately **20–23 s** in those local native checks. No performance optimization is claimed.
- **The separate sector-seam ownership ambiguity remains an analytic-SC guard blocker. Overlapping elements remain deferred.** This fix does not implement the periodic covariance solver, `MATCHRADIAL`, new MATCH space-charge attributes or analytic particle space charge. The issue stays open.

### Previous integrated validation — stable 6D modes/normalization commit

- **186/186 CTest entries passed**, including **all 15 multi-rank MPI entries**, in **70.15 seconds**, Release/OpenMP with Clang 21.1.8. Command: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`; existing configured MPI launcher unchanged. No skipped tests.
- **17 new regression cases passed on both one and two ranks**, through `TestCanonicalModes6D` / `TestCanonicalModes6DMPI`. C++ fixtures only; no OPAL input files are executed.
- Coverage includes independent rotations with both Krein signs; known coupled canonical similarities/invariant covariances; 24 distinct coupled-map/covariance parameter cases per rank; arbitrary numerical action scales, common scales `1e-150`/`1e150` and extreme physical squeezes; hyperbolic/complex-quartet instability; noncanonical unit-circle maps; integer/half-integer, Jordan, degenerate and poorly conditioned spectra.
- Williamson checks include known eigenemittances, covariance reconstruction, independent trace invariants of `(J*Sigma)^(2p)` for p=1,2,3, equal actions, covariance mixing, action restoration, and action preservation through both analytic space-charge kick profiles. Mode tracking tests cover phase reordering, ambiguous overlap and sign changes. TPS tests cover scaling, truncation preservation and invalid boundary metadata/convention/units/order/affine/nonfinite inputs. Deterministic results agree exactly across ranks.
- Full build and focused TPS Doxygen passed with **zero compiler/Doxygen warnings**; formatting and diff checks passed. All six committed files were SHA-256 verified against the tested snapshot before publication. No existing numerical tolerance or 4D analysis behavior changed.
- A spurious skew-diagonal residual found in an extreme-squeeze test was fixed by respecting the exact zero skew diagonal and evaluating the canonical basis residual from its upper triangle. No tolerance was relaxed.
- All earlier MATCH/MOMENTS, tensor, coordinate/kick, NS transport and legacy integration regressions are included in this full suite. CPU/OpenMP checked locally; no local GPU validation claimed. Local records: `~/git/opalx-documents/prs/693/match-694/modes6d-validation/`.

### Previous integrated validation — NS/Strang transport commit

- **184/184 CTest entries passed**, including **all 14 multi-rank MPI entries**, in **69.83 seconds**, Release/OpenMP with Clang 21.1.8. Command: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`; existing configured MPI launcher unchanged.
- **10 new regression cases passed on both one and two ranks**, through `TestSpaceChargeTransport` / `TestSpaceChargeTransportMPI`. C++ fixtures only; no OPAL input files are executed.
- Coverage: actual half-map/path construction for NS=1/2/4/8/64; unequal halves in a varying conservative quadrupole; midpoint density evolving across slices and recomputed for changed input covariance; independent RMS moment-ODE comparisons for drift and varying fields, both analytic profiles; zero current, canonical form and ambient TPS order restoration; body/ownerless coverage; recorded/newly sampled overlap and RF rejection; invalid/affine/nonlinear inputs; exact rank agreement of covariance and composed Jacobian.
- Independent reference: fine scalar RK4 integration of `dSigma/ds=A(Sigma,s)*Sigma+Sigma*transpose(A(Sigma,s))`, sharing only the separately validated analytic tensor, not the production maps/kicks/Strang schedule. Reference refinement 1024→2048 steps changes scaled covariance by less than `1e-10`.
- Observed NS refinement orders across both profiles and both external-field fixtures: **2.00003–2.00028**. Varying-field errors versus the independent reference are:

| NS | Uniform ellipsoid | Gaussian RMS |
|---:|---:|---:|
| 1 | 7.323726e-06 | 7.935320e-06 |
| 2 | 1.830583e-06 | 1.983442e-06 |
| 4 | 4.576245e-07 | 4.958369e-07 |
| 8 | 1.144038e-07 | 1.239568e-07 |

The error is `sqrt(sum_ij((Sigma_NS-Sigma_ref)_ij/sqrt(Sigma_initial_ii*Sigma_initial_jj))^2)`.

- Full build and focused TPS/optics Doxygen passed with **zero compiler/Doxygen warnings**. Formatting and diff checks passed; the 12 committed files were SHA-256 verified against the tested snapshot before publication.
- A station-accumulation defect found during development was corrected by retaining actual localized path values instead of relabelling them exact. The new station regression budget is derived from the inherited localization floor; **no production tracker tolerance was changed**.
- All prior MATCH/MOMENTS, tensor, coordinate/kick and legacy OrbitThreader integration/membership regressions are included. CPU/OpenMP checked locally; no GPU hardware validation claimed. Local records: `~/git/opalx-documents/prs/693/match-694/strang-transport-validation/`.

### Previous integrated validation — 6D coordinate and TPS-kick commit


- **182/182 CTest entries passed**, including **all 13 multi-rank MPI entries**, in **72.00 seconds**, Release/OpenMP with Clang 21.1.8. Command: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`; the existing configured MPI launcher was used unchanged.
- **15 new GTest cases passed on both one and two ranks**, through `TestSpaceChargeMap` / `TestSpaceChargeMapMPI`. C++ fixtures only; no OPAL input files are executed by these tests.
- Coordinate checks use independently constructed nonlinear section events and RK4 Lorentz flow back to a common time, central-difference Jacobians/refinement, every chart inverse/covariance round trip, magnetic gauge signs, existing transverse MATCH compatibility and species/gauge mismatch rejection.
- Kick checks cover full correlated-density conversion; canonical symplecticity and all three covariance symplectic power invariants; existing Lorentz fields plus an independent SI time-impulse calculation at reference momenta 0.01, 2 and 50; charge/path/rest-energy scaling; extreme finite impulse scales; nearly tangent derivatives; reversal; ambient TPS order 0/1/4/EXACT; exact composition with existing external drift maps including longitudinal slip; zero-force identities, invalid inputs and MPI rank agreement.
- `tps.map_context` parameter validation/composition regressions passed. All previous MATCH/MOMENTS, analytic tensor and TPS tests are included in the full suite.
- Full build and focused TPS/optics Doxygen passed with **zero compiler/Doxygen warnings**; formatting and diff checks passed. The 11 committed files were SHA-256 verified against the tested snapshot before publication.
- Numerical comparisons have documented regression error budgets; no existing acceptance tolerances were relaxed. CPU/OpenMP was checked locally; GPU hardware validation is not claimed. Local reproducible records: `~/git/opalx-documents/prs/693/match-694/space-charge-map-validation/`.

### Previous integrated validation — analytic tensor commit


- **180/180 CTest entries passed**, including **all 12 multi-rank MPI entries**, in **70.61 seconds** on Release/OpenMP, Clang 21.1.8. Command: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`; the existing configured CTest MPI launcher was used unchanged.
- **12/12 new GTest cases passed** in `TestAnalytic3DFieldTensor`. C++ fixtures only; no OPAL input-file execution, particles or mesh required.
- Regression coverage: uniform-sphere normalization; independent exact Gaussian radial force averaging and the core/RMS distinction; independent triaxial integral and Poisson trace; analytic prolate/oblate limits through RMS size ratios of `1e6`; rotations, axis permutations and longitudinal coupling; degenerate/nearly equal axes; signed-charge/size/profile scaling; extreme SI scales; quadrature refinement/error estimates; existing LorentzBoost/reference-force agreement at gamma 1, 2 and 100; zero charge, invalid inputs and numerical failures.
- Independent SciPy QUADPACK reference checks passed. The spherical Gaussian core/RMS coefficient ratio is `2.8284271247461907`.
- Full build passed with **zero compiler warnings**. Strict focused analytic Doxygen passed with **zero warnings**; formatting and diff checks passed.
- The five committed source/build files were SHA-256 verified against the tested snapshot before publication. No numerical production tolerances or existing tracker behavior were changed. Default tensor comparisons allow `2e-10` relative error against a `1e-10` integration target; the independent relativistic comparison budgets both floating-point cancellations using their operation scales.
- CPU/OpenMP validation only; local GPU hardware was not exercised. Reproducible local records are under `~/git/opalx-documents/prs/693/match-694/analytic3d-validation/`.

### Previous MATCH/MOMENTS validation (before analytic tensors)


- **179/179 CTest entries passed**, including **12 multi-rank MPI entries**, after integrating the latest TPS review fixes and the complete MOMENTS implementation. Release/OpenMP, Clang 21.1.8; `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j2` completed in 74.30 seconds.
- Full build, formatting and diff checks passed. TPS Doxygen generation passed with **zero warnings**.
- New MATCH tests use C++ fixtures; no OPAL input-file runs were added to unit_tests.
- Regression coverage includes analytic/coupled covariance and canonical conversion, unsupported maps/invalid inputs, forward MOMENTS parsing, correlation override, count/width/emission validation, source restrictions, nontrivial frame/magnetic-force conversion, three-sigma population correction and preservation of the ordinary cutoff convention.
- The correlated six-coordinate sampler check uses 400,000 particles and an entrywise margin `0.015 * sigma_i * sigma_j`: at least six Gaussian standard errors and below the 2.6663% uncompensated diagonal bias.
- CPU/OpenMP was checked locally. ASan remains deferred; no local CUDA/HIP hardware validation is claimed.

### Standalone native DBA studies

Reproducible inputs/scripts/results are in local `~/git/dba-lattice/dba-match-1`, outside unit_tests. These integration studies were performed before the latest TPS merge; the final integrated unit suite above was run afterward.

- Nine native rejection cases passed: delayed source, offset source, two sources, wrong INITIALORBIT execution, conflicting TRACK time, nonzero ZSTART, SPECTRALTUNES, missing MATCH and a second RUN.
- Native MOMENTS launch inherits the reference without explicit INITIALORBIT and ignores deliberately conflicting transverse SIGMA/CORR inputs.
- Full native one-turn tracking with 256 particles conserves IDs/counts and total macroparticle charge on one and two ranks. At `DT=2.5e-11 s`, the target-whitened covariance L2 difference from TPS transport of the **same launch sample** is **0.00872% on one rank** and **0.01348% on two ranks**. Rank-dependent seeds give different ensembles, so particle lists are not compared across rank counts.
- Define `L*transpose(L)=Sigma_target` and `e4 = ||inverse(L)*(Sigma_sample-Sigma_target)*transpose(inverse(L))||_F/2`. Across six seeds per size, native MOMENTS sampling followed by one **TPS turn** gives:

| Particles | RMS transverse second-moment L2 error |
|---:|---:|
|256|13.2720%|
|1,024|6.6857%|
|4,096|3.4030%|
|16,384|1.7596%|
|65,536|0.8231%|
|262,144|0.4230%|

The fitted slope is **-0.4982**, consistent with Monte Carlo `N^-1/2`; no cutoff-bias floor is observed. The initial longitudinal-block error at 262,144 is 0.2487%. Initial and one-turn transverse errors coincide as expected for a matched normalized linear map; this is not independent native-tracking validation.

One-turn histograms, CSV/JSON results and PNG/PDF figures were generated. High-N convergence uses TPS, **not** native element tracking at 262,144 particles. A prior 1,024-particle native run exceeded its 600 s limit under standard all-particle boundary refinement; it remains recorded as incomplete, not a pass. No experimental boundary subsampling was enabled.

The native 256-particle finite-sample covariance errors versus the target are about 11.3%/9.8%; those sampling fluctuations are distinct from the much smaller native-minus-TPS transport difference. Longitudinal bunch length evolves from approximately 1 nm to 0.284 mm in the one-rank DBA run: the transverse MATCH does not impose longitudinal equilibrium. Earlier explicit SIGMA/CORR studies in this issue exposed the 2.6663% uncompensated cutoff bias; the current MOMENTS population policy corrects it.

## Remaining acceptance hardening

Implemented restrictions and the tests listed above do not imply exhaustive coverage of every integration combination. Retain these explicit follow-ups:

- [ ] Extend end-to-end checks for nonzero COF launch time versus zero source T0, alternate sections/energies and repeated independent runs; continue checking single placement/reference addition and historical snapshot behavior.
- [ ] Broaden negative integration coverage for restart/populated reuse, multiple beams/decay/global processes, incompatible references/RINGs and all unsupported emission/image combinations. Validate diagnostics occur before particle allocation/sampling.
- [ ] Add dedicated end-to-end polarization checks and small/odd/non-divisible particle-count/allocation/charge cases. Ordinary unspecified/zero-count fallback remains a separate distribution audit concern; MOMENTS requires an explicit positive count.
- [ ] Verify ordinary checkpoint restoration neither resamples nor repositions particles, and expand reused-Distribution independence and ordinary emission/multi-beam regression coverage.
- [ ] Publish the prepared User Guide changes and portable DBA example/results through their appropriate repositories/CI, and collect GPU/backend CI validation. Local examples currently remain in the DBA testbed.

## Follow-up physics: transverse coasting KV workflow complete; Gaussian and finite-bunch 6D matching pending

1. Coupled 6D or cyclotron radial–longitudinal matching still needs a defined longitudinal model/constraint and appropriate periodic coordinates. Stable canonical 6D mode analysis/normalization is now available as a host building block; it does not establish that the lattice has a supported longitudinal equilibrium. The old cyclotron matcher cannot be reproduced by the present fixed-energy transverse eigenanalysis; introduce an explicit supported cyclotron/radial–longitudinal mode/flag rather than inferring it from RING.
2. Host tensors, 6D coordinate adapters, analytic RMS kicks, actual-half-map NS transport and stable 6D canonical modes are implemented as described above. **The uncoupled transverse fixed-current coasting-KV outer iteration is now implemented** in [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9), with prescribed actions and fresh-pass self-consistency checks. Next validate collective envelope stability/strong-current continuation, establish the physical finite-bunch 6D periodic-boundary and longitudinal-constraint policies, and extend the iteration using the existing resolved-mode acceptance/assignment machinery. The supported coasting KV model/current/NS attributes and analytic SpaceChargeAlgorithm particle adapter are now wired. Gaussian and finite-bunch 6D command/tracking integration remain future work. Full 3D midpoint density must be recomputed on each trial pass, with a fresh final residual check. **Overlapping-element scheduling stays deferred**.
3. Distinguish a uniform spatial 3D ellipsoid from a unique 6D KV distribution, and a Gaussian RMS linearization from its core gradient/full nonlinear field. Transport the full evolving covariance/density; do not freeze SIGMAZ while claiming a 3D equilibrium. Check whether a periodic longitudinal covariance exists instead of assuming transverse stability establishes it.

The legacy matcher used linearized self-fields, not a PIC solve per matching iteration. Review its singular zero-current formulas and emittance conventions independently; do not restore Boost/FTps. NS refinement against independent moment-ODE integration now establishes second-order convergence for the tested closed RMS model. Physical direct/PIC comparisons and independent reference/FD/quadrature refinement remain separate validation work.

## Dependencies

Build on #692 Part 1 / PR #693; the MATCH branch includes those prerequisites and PR #698. MATCH remains a separate deliverable and does not block nonlinear map construction/analysis in #692. This issue stays open. Transverse fixed-current coasting-KV matching, command integration, KV distribution generation and the consistent native tracking force closure are complete. Gaussian and coupled/finite-bunch 6D matching, the periodic-boundary/longitudinal-constraint policy and full finite-bunch analytic tracking remain future work, building on the completed tensors, coordinate adapters, kicks, host NS/Strang transport and stable 6D modes/normalization. Overlapping elements remain deferred.
