## Objective

Introduce a common TPS-based framework for constructing transfer maps from OPALX elements (including field maps), composing and analyzing those maps, and tracking particles through individual maps or map sequences. Extend this to self-consistent space charge using split operators.

Use the reviewed C++20 TPS library (`tps` namespace, `<tps/tps.hpp>`, CMake target `TPS::tps`), maintained in-tree under `src/tps` and reusing OPALX/IPPL's Kokkos backend. This is the agreed integration choice in place of an external TPS package dependency. The historical baseline remains in the standalone test bed and is not built into OPALX.

This issue tracks three consecutive parts. Completion requires numerical validation and updated mathematical/user documentation, not just API integration.

## Implementation status — 2026-11-24

Part 1 implementation is in PR #693, commits [`34c835e96`](https://github.com/OPALX-project/OPALX/commit/34c835e967619d6dd64f9a3a63d465c899d392a5) and [`cd123a858`](https://github.com/OPALX-project/OPALX/commit/cd123a858878f2a89ae8dee96b5339ec7e8edaa2). The implementation checklist below is checked against the committed code; this does **not** mark regression acceptance or the overall issue complete.

- Complete immutable TPS reference passes retain ownerless intervals and share overlap segments through owner handles. Payload teardown before Kokkos finalization is tested.
- The 6D input solve and diagnostics now use TPS/Kokkos. Finite-difference ray construction and Richardson refinement are preserved.
- COF eigenanalysis uses a checked 4D TPS snapshot and the existing LAPACK backend. Newton's relative-rank pivoted QR, full-tune winding and the independent spectral path are intentionally retained under the agreed Part 1 policy.
- Local validation: **176/176 CTest cases pass**, including one-/two-rank tests and 38 TPS-labelled cases; focused Doxygen has zero warnings. A one-ULP dense-vs-TPS product difference is covered by an independent dot-product roundoff bound; physical/finite-difference tolerances were not widened.
- **CI/regression acceptance remains pending.** PR #693 targets `master`; OpenMP/smoke jobs require the `smoke-compile-checks` label. No successful CI regression result is claimed here. The opt-in PSI COF machine benchmark has not been run locally.
- Parts 2 and 3 remain unimplemented in OPALX. Mathematical Doxygen for the implemented linear scope exists; the full cross-part User Guide/examples and benchmark deliverables remain open.

Current [completion audit](https://github.com/OPALX-project/OPALX/blob/cd123a858878f2a89ae8dee96b5339ec7e8edaa2/src/tps/docs/part1-completion-audit.md), [storage contract](https://github.com/OPALX-project/OPALX/blob/cd123a858878f2a89ae8dee96b5339ec7e8edaa2/src/tps/docs/persistent-storage.md) and [6D numerical contracts](https://github.com/OPALX-project/OPALX/blob/cd123a858878f2a89ae8dee96b5339ec7e8edaa2/src/tps/docs/linear-map-algebra.md).

## Part 1 — Replace all linear-map and tune analysis with the TPS framework

- [x] Inventory all existing linear-map construction, composition, optics and tune-analysis paths, including their coordinate conventions and diagnostics.
- [x] Integrate the reviewed in-tree TPS library into OPALX's C++20 build and install/export configuration, reusing OPALX/IPPL's selected Kokkos backend and Kokkos Kernels.
- [x] Define a common map context: variable ordering, expansion order, input/output reference states and frames, units, momentum normalization, canonical convention, and segment identity/ownership.
- [x] Construct first-order TPS maps from OPALX elements and field-map segments. Preserve reference-plane crossings, field support, overlap handling and path order; count shared overlap segments once.
- [x] Provide explicit identity, composition, evaluation, Jacobian and linear-analysis interfaces. For a sequence, the total map is F_N composed with ... composed with F_1.
- [x] Route linear-map composition/storage and COF linear-map eigenanalysis through TPS; remove superseded 6D elimination/diagnostic kernels and unused compatibility code. Preserve tune outputs and diagnostics, distinguishing eigenmode tunes from tracking-derived estimates. Intentionally retain Newton QR, LAPACK, full-tune winding and the independent spectral path under the agreed Part 1 policy.
- [x] Reuse the validated LAPACK numerical backend already available in OPALX for eigenvalues/eigenvectors and conditioning. Avoid a second independent eigensolver or duplicate LAPACK dependency.
- [x] Repair outstanding TPS map prerequisites: rectangular output transformations and zero-point Jacobians of maps with constant components.

Acceptance:

- [ ] Existing supported linear-map/tune regression cases agree within documented tolerances, with any differences explained. Local numerical coverage passes; external regression/CI acceptance remains pending.
- [ ] Ordered TPS composition agrees with existing matrix products and direct reference-ray derivatives. Matrix-product/analytic derivative unit coverage is implemented; full-sequence machine/direct-tracking equivalence acceptance remains pending.
- [x] Coupled stable, unstable and near-degenerate test matrices exercise eigen-residuals, mode pairing and conditioning.
- [x] Slopes/mechanical momenta are not silently treated as canonical variables. Mechanical-coordinate M^T J M-J values remain explicitly labelled canonical-form diagnostics; canonical symplectic invariance is not inferred without a defined canonical chart.
- [x] Documentation identifies the replacement paths and retired code.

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
- [x] State remaining limitations explicitly. Do not remove baseline/reference validation until replacement behavior is established.

Related boundary/loss handling: #672 and #549. This issue does not assume those element-specific tasks are already complete.
