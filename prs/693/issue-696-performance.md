## Problem

MapContext currently validates duplicate segment IDs by comparing all pairs. composeSequence repeatedly creates contexts with the accumulated IDs, producing O(N^3) validation work for N segments, in addition to polynomial composition and metadata copying.

Michailis reported 0.26 s for 1,000 one-dimensional identity maps and 1.53 s for 2,000 in a local benchmark. These timings are reviewer measurements, not independently reproduced here.

Review: https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696588785
Related: #692 / PR #693. Track independently of the correctness fixes requested before merging.

## Work

- [ ] Replace pairwise duplicate checking with efficient membership validation while preserving the ordered segment vector.
- [ ] Validate sequence-wide IDs and compatible boundaries once where possible; retain validation for public pairwise composition.
- [ ] Avoid repeatedly copying/revalidating accumulated provenance during a sequence when practical, without introducing unchecked public constructors or weakening immutable ownership.
- [ ] Preserve empty/duplicate ID rejection, traversal order, chart checks and composition policies.
- [ ] Document actual complexity. Hash lookup alone removes cubic validation, but repeated accumulated-vector copying can still be quadratic; do not claim linear overall polynomial composition.

## Validation

- [ ] Unit tests for duplicates within a context and across distant sequence positions, empty IDs, ordered provenance, rejected joins and numerical equivalence to pairwise composition.
- [ ] Reproducible host benchmark for identity-map sequences over increasing lengths; separate metadata work from polynomial algebra and report build/compiler/backend, time and memory.
- [ ] Compare scaling before/after without fragile wall-clock assertions in unit tests.
