## Objective

Introduce a common TPS-based framework for constructing transfer maps from OPALX elements (including field maps), composing and analyzing those maps, and tracking particles through individual maps or map sequences. Extend this to self-consistent space charge using split operators.

Use the separately developed C++20 TPS library (`tps` namespace, `<tps/tps.hpp>`, CMake target `TPS::tps`). Integrate a versioned dependency rather than copying the historical OPAL algebra back into OPALX.

This issue tracks three consecutive parts. Completion requires numerical validation and updated mathematical/user documentation, not just API integration.

## Part 1 — Replace all linear-map and tune analysis with the TPS framework

- [ ] Inventory all existing linear-map construction, composition, optics and tune-analysis paths, including their coordinate conventions and diagnostics.
- [ ] Integrate a pinned TPS dependency into OPALX's C++20 build and install/export configuration.
- [ ] Define a common map context: variable ordering, expansion order, input/output reference states and frames, units, momentum normalization, canonical convention, and segment identity/ownership.
- [ ] Construct first-order TPS maps from OPALX elements and field-map segments. Preserve reference-plane crossings, field support, overlap handling and path order; count shared overlap segments once.
- [ ] Provide explicit identity, composition, evaluation, Jacobian and linear-analysis interfaces. For a sequence, the total map is F_N composed with ... composed with F_1.
- [ ] Route all linear-map and tune-analysis workflows through the new framework and remove superseded implementations after equivalence checks. Preserve the meaning of existing tune outputs and diagnostics; distinguish linear eigenmode tunes from tracking-derived frequency estimates.
- [ ] Reuse the validated LAPACK numerical backend already available in OPALX for eigenvalues/eigenvectors and conditioning. Avoid a second independent eigensolver or duplicate LAPACK dependency.
- [ ] Repair outstanding TPS map prerequisites: rectangular output transformations and zero-point Jacobians of maps with constant components.

Acceptance:

- Existing supported linear-map/tune regression cases agree within documented tolerances, with any differences explained.
- Ordered TPS composition agrees with existing matrix products and direct reference-ray derivatives.
- Coupled stable, unstable and near-degenerate test matrices exercise eigen-residuals, mode pairing and conditioning.
- Canonical symplectic checks are applied only in a defined canonical chart; slopes/mechanical momentum are not silently treated as canonical variables.
- Documentation identifies the replacement paths and retired code.

## Part 2 — Enable nonlinear map construction and analysis

- [ ] Extend element/field-map construction to configurable higher orders. Implement TPS-valued field evaluation or a field-jet provider and suitable integration; the existing double-only field interface is insufficient for arbitrary-order DA propagation.
- [ ] Define interpolation smoothness, cell/support crossing, aperture and time/RF policies. Establish the supported element set and explicitly reject unsupported cases.
- [ ] Add recentering/reexpansion about a reference or closed orbit, formal map inversion, and coordinate conjugation/normalization.
- [ ] Add nonlinear analysis primitives: Poisson brackets, Lie operators/factorization, normal forms, resonance handling, and amplitude-dependent tunes/chromatic coefficients where the coordinate/model definitions support them.
- [ ] Support tracking through individual nonlinear maps and composed maps, with batch evaluation, reusable workspaces, intermediate aperture/diagnostic handling, validity checks and versioned map/context persistence.
- [ ] Replace global mutable execution settings with an explicit context/workspace suitable for concurrent map construction and tracking.

Acceptance:

- Analytic drift, quadrupole and sextupole cases verify coefficients, composition direction, Jacobians and inverse/conjugation identities.
- Representative OPALX field-map cases demonstrate convergence with map order and integration/interpolation resolution against direct tracking.
- Report validity regions and separate map truncation, field interpolation and integration errors.
- Long-term tracking and normal-form results are checked against appropriate reference solutions; polynomial truncation alone is not taken as proof of symplecticity.

## Part 3 — Enable map tracking with space charge using split operators

- [ ] Combine external-field map transport with OPALX's existing self-consistent space-charge solver through a documented split-operator scheme.
- [ ] Start with a symmetric second-order composition, for example an external half-step, a space-charge full-step, and an external half-step. Define the independent variable, field-solve location, time/reference advancement and coordinate transformations consistently.
- [ ] Recompute charge deposition/fields from the intermediate particle distribution as required by the scheme. A frozen single-particle map must not silently replace collective evolution.
- [ ] Preserve boundary conditions, apertures/losses, particle weights, diagnostics and supported execution backends. Avoid double-counting external fields or collective kicks.
- [ ] Make splitting step size, map order, rebuild/reuse policy and validity/fallback behavior explicit user settings.

Acceptance:

- Zero-charge tracking reduces to external-map tracking.
- Controlled weak/strong space-charge benchmarks agree with direct OPALX tracking under refinement.
- Demonstrate the expected splitting convergence in cases where the substep accuracy supports it, separately from map and field-solver error.
- Check relevant emittance/envelope, energy and conservation diagnostics with justified tolerances.
- Validate single-rank and multi-rank behavior, including redistribution/deposition and reproducibility limits.

## Cross-cutting deliverables

- [ ] Mathematical Doxygen documentation and User Guide examples for construction, composition, normalization, analysis and split tracking.
- [ ] Reproducible benchmarks for map construction, composition, analysis and tracking throughput/memory, including comparison with direct tracking at matched accuracy.
- [ ] State remaining limitations explicitly. Do not remove baseline/reference validation until replacement behavior is established.

Related boundary/loss handling: #672 and #549. This issue does not assume those element-specific tasks are already complete.
