# Michailis review discussion — 2026-11-25

Reviewed PR693 head7f8fe06a4 and current source. User requests discussion first;
no code changes, replies, thread resolutions, issue creation or commits made.
Reviewer MichZampetakis requests three pre-merge fixes: boundary continuity,
cache traversal lifetime and scalar-division copy-on-write. Other four findings
can be follow-ups according to review. Findings below are source-supported;
reviewer ASan/benchmark/reproducer results have not been independently rerun.

## src/Algorithms/LinearTransferMapBuilder.cpp — original line 487

Skipping a short interval here leaves the adjacent maps with different reference states at their shared boundary. Two drifts separated by `5e-13 m` fail with compose: `boundary charts differ`. Can we coalesce the boundary states before constructing the segment maps?

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696534292

## src/tps/Algebra/Tps.hpp — original line 577

`multiply()` can rebuild the monomial cache while this loop holds a reference to a traversal record. AddressSanitizer caught a use-after-free during nonlinear substitution. Can we make the traversal data stable across cache growth in `Tps::substitute`?

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696565788

## src/tps/Algebra/Tps.hpp — original line 443

Dividing a copied component of an identity map by two changed the original map’s output at `x = 2` from `2` to `1`. Can we call `unique()` before writing the coefficients, as scalar `operator*=` does?

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696577702

## src/tps/MapContext.hpp — original line 64

Each composition checks all pairs of accumulated segment IDs, making sequence composition cubic in the number of segments. In a local benchmark with one-dimensional identity maps, 1,000 segments took 0.26 s and 2,000 took 1.53 s. Can we validate IDs once for the sequence while preserving traversal order?

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696588785

## src/tps/Algebra/VpsMap.h — original line 184

`identity.substitute(identity)` throws with the default settings because `EXACT` is passed as a cache order. Can we resolve it to the finite polynomial degree needed for the operation?

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696600890

## src/tps/Algebra/Tps.hpp — original line 636

A scalar TPS fails to read back its own stream output. Extraction sets `failbit` and leaves the destination unchanged. Can we make the reader accept the format the writer emits and add a scalar round-trip test?

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696619346

## src/tps/Algebra/Vps.hpp — original line 197

Extraction writes into the destination instead of the sized temporary, so reading into a default-constructed `Vps` throws. Can we read into the temporary and assign it to the destination after extraction succeeds? Please cover the default-constructed case in the round-trip test.

https://github.com/OPALX-project/OPALX/pull/693#discussion_r4696630416

## Discussion recommendations

Boundary: do not loosen exact chart checks. Build coherent shared boundary states
for near-coincident events, preserving ownership/overlaps and start/end transport;
retain short physical transport if coalescing cannot be justified. Test tiny gaps,
overlap, coincident events and final tiny interval against analytic/direct transport.
Cache: global order fixed does not freeze allocation. Growth replaces subTable;
references held across multiply can dangle. Snapshot original traversal or stable
ownership, not only current record; inspect scalar/matrix/vector substitution.
Map::compose prewarms cache but does not protect all raw public substitution paths.
Test fresh caches, several variable counts, order growth, ASan, analytic coefficients.
Division: unique() missing; detach before coefficient writes after zero validation.
Test copies/components, Map immutability, nonmutating /, zero-division unchanged state;
review reference-aliasing of divisor as a separate edge case.
Provenance: constructor pair checks O(k^2) repeated by sequence -> O(N^3).
Hash validation alone reduces validation cost but accumulated vector copies remain
quadratic; do not claim linear sequence composition without separating that work.
Preserve traversal order and rejection of duplicates; benchmark reproducibly.
EXACT: resolve sentinel to finite required polynomial bound respecting input jet
precision; never send sentinel to cache builder. Test default identity, nonlinear,
constant and rectangular maps with explicit-order comparison.
Streams: scalar get reads extra coefficient and omits assignment in scalar branch;
Vps get fills destination instead of sized temporary. Fix transactionally, test fresh
and presized destinations, zero/nonzero scalar, polynomial/multi-component vectors,
whitespace and malformed/truncated input with unchanged destination on failure.

No implementation authorization yet. Proposed order: fix three blockers with
regressions, then decide whether four additional findings stay in this PR or get
explicit follow-up issues. Stream issues are related and best handled together.
