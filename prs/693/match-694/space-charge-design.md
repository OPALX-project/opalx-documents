# Proposed 3D analytic space-charge matching

Status: design for discussion, 26 November 2026. No production space-charge code or MATCH NS attribute has been added. The MOMENTS integration and its validation are separate completed work in the local feature branch.

## Recommended scope

First implement a host-only 6D covariance transport engine with explicit coordinate transformations, analytic ellipsoidal self-fields and midpoint matrix kicks. Then solve its periodic covariance problem. Finally expose the same field physics to particle tracking through the existing SpaceChargeAlgorithm boundary. Keep one species, one bunch, a static magnetic RING and free-space self-fields initially; reject images, conducting pipes, trains, binning and emission explicitly rather than silently ignoring them.

The existing MATCH solves a fixed-energy transverse 4D equilibrium. Prescribing SIGMAZ/SIGMAPZ does not extend that solve to 6D. In the DBA test, native one-turn tracking takes sigma_z from about 1 nm to 0.284 mm. Longitudinal path-length/dispersion dynamics must therefore be transported, not frozen while computing density. Determine whether a stable periodic 6D covariance exists; do not infer that from transverse stability, or assert in advance that every static ring requires RF. Longitudinal space charge and radial–longitudinal coupling may change that stability problem.

## Fit the existing design

The current boundaries are:

- `SpaceChargeSolver`: stable tracker-facing dispatcher and accounting.
- `SpaceChargeAlgorithm::solve`: replaces particle E [V/m] and B [T] in tracker axes; preserves R [m], P [p/(mc)], Q and dt apart from migration/reordering. It does **not** kick momentum.
- `SpaceChargeConfig`: CartesianPIC3D or FFT2D5 configuration values; `SpaceChargeFactory` selects the algorithm. A mesh-free analytic ellipsoid is another algorithm, not a grid Poisson backend.
- `SpaceChargeFrames`: rotations/translations of particle coordinates, distinct from Lorentz boosts.
- `CartesianPIC3D/RelativisticFieldComposer`: already supplies LorentzBoost for rest electric field to lab E/B. Extract the value-only boost helper to a backend-neutral header if needed, keeping the existing PIC behavior and tests.
- `ParallelTracker`: owns transport and kicks. Its current default SCFIELDUPDATE=MIDPOINT evaluates space charge after the first half drift. Preserve that ownership and scheduling.

Suggested shared physics under `src/SpaceCharge/Analytic3D/`:

1. Immutable model/configuration: profile, signed total charge [C], centroid, SPD spatial covariance [m²], boost and free-space boundary policy.
2. Host evaluator: principal axes, scale-normalized one-dimensional quadrature, rest electric field and symmetric field-gradient tensor. Return error/convergence information, not unchecked integral values. Handle spherical and nearly equal axes continuously, with no eigenvector-direction dependency in degenerate eigenspaces.
3. MATCH adapter: obtains the RMS linear force tensor from the covariance model and builds a first-order TPS kick. It owns no particle container or random sampler.
4. Future `Analytic3DAlgorithm`: uses the same model, fills particle E/B through Kokkos kernels, and leaves momentum updates to the existing pusher. Frozen and quasi-frozen moment updates should be explicit modes. Diagnostics report model updates separately from Poisson backend solves.

Do not make MATCH instantiate a particle bunch or run a PIC solve. Host quadrature produces small immutable arrays suitable for device copies later; nonlinear full-field GPU evaluation is a separate implementation decision.

## What other codes establish

[Xsuite's official documentation](https://xsuite.readthedocs.io/en/doc-theme/collective.html) distinguishes frozen Gaussian, quasi-frozen Gaussian and PIC space-charge treatments. Its analytic `SpaceChargeBiGaussian` uses a transverse bi-Gaussian field with a longitudinal profile; its optional longitudinal kick is an additional feature. `SpaceCharge3D` is a PIC element. These are useful architecture and crosscheck references, but the analytic model is not a general 3D ellipsoidal Gaussian integral.

[PyHEADTAIL TransverseGaussianSpaceCharge](https://github.com/PyCOMPLETE/PyHEADTAIL/blob/dec5fd37dbc494e766b71bda874d218c6efc3974/PyHEADTAIL/spacecharge/spacecharge.py) applies slice-wise Bassetti–Erskine transverse kicks, using slice centroids, RMS sizes and line charge. Its longitudinal space-charge model is separate and has its own long-bunch/pipe assumptions. Reusing a transverse formula plus an independent longitudinal approximation would not implement the requested full 3D model.

Exact inspected source revisions: PyHEADTAIL `dec5fd37dbc494e766b71bda874d218c6efc3974`, Xfields `005368b944f52cd75e540a0684513cd2f7c81a45`; source snapshots are in `research/` beside this note.

[Sacherer, RMS Envelope Equations with Space Charge (1971)](https://proceedings.jacow.org/p71/PDF/PAC1971_1105.PDF) motivates a least-squares force linearization for RMS evolution and a 6x6 covariance description. Its closure assumes controlled/known emittance evolution. It does not make a Gaussian moment model an exact nonlinear Vlasov equilibrium.

## Precisely define KV and Gaussian

For the proposed bunched 3D KV option, use the name **uniform spatial ellipsoid**, with principal semiaxes a_i=sqrt(5)*sigma_i. Its internal electric field is exactly linear. Classical transverse KV refers to a special 4D phase-space distribution; a uniform spatial 3D ellipsoid does not by itself specify a unique 6D phase-space sampler. Record that distinction in the API and output. Initially an explicit `UNIFORM_ELLIPSOID` name is safer than claiming a universal 3D KV distribution.

For Gaussian matching, use an **RMS force closure**, not the on-axis field gradient. Let C=<r r^T> be the rest-frame spatial covariance and F(r) the self-force. The least-squares coefficient is A_RMS=<F r^T>C^-1. Gaussian integration by parts gives A_RMS=<dF/dr>. Convolution of the field kernel with two equal Gaussians gives the useful identity

    A_RMS(C) = A_core(2 C) = A_core(C)/(2 sqrt(2))

for a centered free-space 3D Gaussian with fixed total charge. This is our derivation for the proposed model, not a statement about the Xsuite implementation. The distinction matters: the core coefficient is about 2.828 times stronger than the RMS coefficient. In the long-beam 2D limit, the analogous factor is 2.

Linear RMS transport conserves the chosen canonical eigenemittances by construction. It models envelope dynamics; it omits nonlinear filamentation, halo and self-field emittance growth. A Gaussian particle distribution under its full nonlinear self-field is not guaranteed to retain its shape or moments indefinitely. The existing three-sigma compensated sampler is also not an exact unbounded Gaussian, so quantify that model discrepancy in particle crosschecks.

## 3D field integrals and units

In principal rest axes, take k=1/(4*pi*epsilon_0), signed total charge Q [C], covariance eigenvalues sigma_i² [m²]. For a Gaussian, the on-axis electric field coefficient E_i=A_i r_i is

    A_core,i = k Q / sqrt(2*pi)
               * integral_0^infinity ds / [(sigma_i²+s) sqrt(product_j(sigma_j²+s))].

For a uniform ellipsoid, replace sigma_i² with a_i² and the prefactor by 3 k Q/2. For a sphere this gives A_i=kQ/a³, providing an exact normalization check. Gaussian RMS coefficients use 2 sigma_i² in the Gaussian integral. Rotate the diagonal tensor back to the chosen rest axes; retain off-diagonal x–z/y–z terms.

These formulas describe free space and quasistatic self-fields of a narrow-spread bunch with a single reference boost. They do not include conducting boundaries, retardation, radiation or energy-bin corrections. Use signed Q and signed species charge consistently: like-charge self-forces defocus for either sign of species charge.

For a reference aligned with local +z, D=diag(1,1,gamma). In the same approximation used by a single-boost quasistatic model, C_rest=D C_lab D. Boost rest E to lab E/B using the existing field helper. At the reference velocity, the electric-equivalent self-force tensor is

    F/(q_e e) = H r,   H = D A_rest D / gamma.

H is symmetric. For normalized mechanical u=p/(mc), reference path increment h [m], rest energy E0 [eV] and charge number q_e, the thin kick is

    r+ = r-,   u+ = u- + h * q_e/(beta E0) * H r-.

The numerical eV/elementary-charge conversion is already incorporated in this expression, with H in V/m². Validate this path-length expression against the existing time-based pusher and LorentzBoost, including gamma=1 and relativistic suppression; do not independently implement competing boost conventions. All kick and external-map charts must be transformed consistently to a canonical 6D chart for symplectic/emittance checks.

## NS and the split operator

Proposed meaning: NS is a positive integer number of matching subintervals/kicks per isolated finite-length element. Each interval of length h has two external half-transports with one full integrated SC kick in the middle. Thus NS=1 means two external halves and **one** kick; NS=2 means four halves and **two** kicks. NS does not select the particle tracker's DT.

For one subinterval:

    Sigma_a = M_left Sigma_in M_left^T
    K = K(h, spatial_covariance(Sigma_a), total_charge)
    Sigma_b = K Sigma_a K^T
    Sigma_out = M_right Sigma_b M_right^T

In column-vector order the map is M_right K M_left. The covariance entering the kick must already include the first half-transport. A position-only potential kick leaves the spatial covariance unchanged, so its density coefficient can be evaluated explicitly there. Use the actual external transport on each half; do not take a matrix square root of a whole-element map. Curved reference frames and normalized coordinates require explicit entrance/midpoint/exit chart conversion.

OPALX fields can overlap. Existing LinearTransferMapBuilder segments represent unique physical path intervals with possibly several nominal owners, and include unowned intervals. Apply each SC path increment once. Before exposing NS, define a deterministic shared interval schedule: split at nominal-owner transitions, then subdivide each interval sufficiently to satisfy the length/NS resolution requested by every active owner. Adjacent-owner requests can therefore add kicks beyond NS per element. Use a separately documented drift interval policy when there is no owner. Zero-length elements have external kicks but no SC path length. The reported path integral and kick count must make this visible; never add one independent SC kick for every overlapping owner.

Second-order convergence applies to the split **closed moment model** with sufficiently accurate external half-maps and field quadrature. It does not remove finite-difference, field interpolation, reference integration or nonlinear closure errors.

## Full matching and staged implementation

1. Introduce/test the host analytic 3D tensor, units, boost and profile definitions. No parser or tracking changes yet.
2. Add 6D covariance transport over the unique reference-path slice schedule; make all conversions between the existing external-map coordinates (x,x',y,y',zeta,delta), local common-time (r,u), and canonical coordinates explicit and invertible. The fixed-energy 4D COF map cannot supply the missing longitudinal/dispersion rows. Reuse the existing TPS map algebra and LAPACK machinery; extend the present 4D normal-mode validation deliberately.
3. Add MATCH NS and analytic model selection. At each iterate, propagate the full covariance, recompute midpoint density, compose the turn, normalize requested mode emittances and test periodicity. Use SPD-preserving damping, convergence limits and a final fresh pass to verify the reported solution. A 6D periodic solve needs a defined longitudinal emittance/constraint and stable modes; do not reinterpret SIGMAZ/SIGMAPZ as a proven equilibrium. Fail clearly for marginal or unstable longitudinal motion. Record model, charge, NS, quadrature/map errors, canonical normalization, residuals and actual slice schedule in the result.
4. Add the shared-field SpaceChargeAlgorithm adapter and particle comparisons. Keep the current solver/pusher contract and SCFIELDUPDATE behavior. Specify full nonlinear Gaussian field tracking versus RMS-linear tracking separately so users know which model a comparison tests.

## Required validation

- Zero charge gives identity kicks and the existing zero-current maps.
- Sphere limits, nearly equal axes, elongated/flat ellipsoids, rotated/tilted covariance, off-diagonal tensors, SPD rejection and quadrature refinement.
- Like-charge sign, charge/size/length scaling, beta/gamma factors, field-to-pusher agreement and unit consistency.
- Gaussian RMS coefficient versus direct distribution averaging; explicitly reject substituting the core coefficient. Uniform ellipsoid RMS field agrees with its exact internal field.
- A known linear 6D fixture: canonical symplecticity, preserved eigenemittances, reversibility and periodic covariance. NS refinement 1,2,4,8 shows second-order error until independent map/quadrature errors dominate.
- Physical unique-path coverage with drifts, zero-length elements, overlaps and nontrivial frames; no doubled charge/path length.
- Stable and unstable longitudinal fixtures, marginal-mode diagnostics and a failed covariance iteration leaving no accessible result.
- C++ unit fixtures only. Standalone DBA/FFA studies for element tracking and PIC comparisons, with particle number, mesh, timestep and NS refined independently. Single-rank and MPI tests for any moment reduction/field provider. Device tests belong to the tracking adapter stage.
