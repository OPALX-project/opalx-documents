# Review 6085264970: relevance before changes

The [review](https://github.com/OPALX-project/OPALX/pull/693#pullrequestreview-6085264970) examines `7f4e13f18620d30761448483a409f66a5998e82b`. That remains the current PR #693 head and local `opalx-tps` HEAD. The relevant TPS, ownership and map-storage files are byte-identical in the MATCH branch (`d5d49543b`); hashes are recorded in `comparison.json`. All four findings are reproducible and remain applicable.

No production source, unit-test registration, branch, commit or GitHub discussion was changed. Scratch diagnostic sources, executables and evidence live in this directory. The previous uncommitted MATCH grid-cell fix and the existing untracked `opalx-tps/HANDOFF-TPS-tests.md` are untouched.

## 1. Shared beamlines: ordered view and retained pass disagree

[Comment](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4717069927). `OpalBeamline.cpp:175–194` reconstructs its owner view from mutable element attachments. `publishTransferMapPass()` replaces those attachments on shared element objects, while each beamline independently retains its own immutable pass.

Reproduced on both one and two MPI ranks using the existing C++ fixture:

```text
OWNER_MISMATCH A_snapshot=reference-pass:0 B_snapshot=reference-pass:1 A_view_has_A=0 A_view_has_B=1
CLEAR_MISMATCH A_snapshot_retained=1 A_view_empty=1
```

A and B share a drift, publish different passes at different reference momenta, and A then reports B's maps through the ordered accessor. Clearing B also empties A's ordered view while A retains its pass. For partial sharing, the accessor's element-by-element traversal can combine foreign shared-element maps with A's private-element maps.

This complements the previous invalidation fix: that fix clears stale attachments when a shared lattice is extended, but does not make two separately published passes coexist coherently. It is an ownership/provenance defect, not an eigensolver or TPS numerical defect, and occurs in serial execution without a race. Agree with the reviewer's pre-merge priority.

Smallest fix: stage the ordered owner view as beamline-owned data together with its immutable pass; return that snapshot instead of rereading mutable element attachments. Preserve sorting, segment deduplication and omission of ownerless intervals. Update copy/assignment/swap/merge/clear/publication consistently. The immutable `TransferMapPass` must continue to avoid owning nominal elements. Element-level attachments can remain the documented most recently published view; they cannot represent two independent beamline calculations simultaneously.

Tests needed: A/B publication in both orders; fully/partly shared ownership; different reference momenta; foreign clear/recalculation; local invalidation; copied/assigned/swapped/merged lattices; ownerless segments; failed publication leaves both accessors unchanged. Run one/two ranks. Every ordered entry must belong to that same beamline's retained pass.

## 2. Filtering captures a temporary global precision

[Comment](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4717080958). `Tps.hpp:203` creates the filtered representation using `getTruncOrder()`, which is the minimum of stored precision and the current global cap. The coefficient copy nevertheless uses stored degree.

Reproduction: store `2+x²`, cap globally at one, filter through degree two, restore the cap, add `x`:

```text
FILTER stored_x2=1 precision_after_restore=1 sum_stored_order=1 sum_x2=0
```

The quadratic coefficient initially survives but the filtered series records precision one permanently, so later arithmetic drops it. This violates the documented filter contract to retain precision. The previous bounds/empty-range fixes remain correct; precision provenance is a separate issue.

Under the user's fixed-order-per-run policy, the exact cap/restore example is outside the usual raw-scalar workflow, reducing immediate operational relevance. However, `Map.hpp:10–18` deliberately overrides/restores the scalar cap internally. That does not prove normal context-map composition currently loses data: its filtering usually explicitly requests the same lower order. The public scalar filtering contract remains inconsistent, and nonlinear/mixed-order workflows should not inherit accidental precision loss.

Smallest fix: preserve the source representation's stored precision in `filter`, while retaining its existing selected coefficient range. Do not raise the order promised by a `MapContext`. Tests should distinguish stored precision from the effective cap, including exact/finite source precision, empty ranges and subsequent arithmetic after restoration.

## 3. Scalar multiplication aliases its factor

[Comment](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4717091489). `Tps.hpp:431–437` captures the scalar by reference while modifying the coefficient array. Reproduced:

```text
ALIAS constant=4 x=12 expected_constant=4 expected_x=6
```

For `p=2+3x; p*=p[0]`, updating the constant changes the multiplier from two to four before the linear coefficient is processed. This is relevant even at first order and is not dependent on changing global truncation. Existing nonaliased scalar multiplication and scalar-assignment tests do not cover it. No matching direct self-coefficient multiplication was found in the current production COF/MATCH path.

Smallest fix: copy the factor before detaching/writing, matching scalar division's existing approach at `Tps.hpp:443–448`. Test aliases to constant and nonconstant coefficients, ordinary factors, and copy-on-write variants. This is a small, general correctness fix worth doing before merge even though the reviewer permits a follow-up.

## 4. Three-digit exponents silently corrupt serialized data

[Comment](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4717101546). `Tps.hpp:688` uses a minimum field width without an explicit separator. Reproduced with a one-variable degree-100 polynomial, which needs only 101 coefficients:

```text
Tps 100 2147483647 1
    1.00000000000000e+00100
    0.00000000000000e+00 -1
ROUNDTRIP fail=0 constant=1e+100 x100=0
```

The first exponent merges into the scientific coefficient token. The reader reports success but returns a different polynomial. This is distinct from the previously fixed sparse stream allocation/reader defects. The current first-order and planned low-order 6D maps do not reach exponent 100, and MATCH/COF JSON exports do not use this polynomial stream format. Practical priority is therefore lower, while the data-corruption claim is valid.

Smallest fix: explicit whitespace between coefficient and every exponent; keep alignment only as presentation. Tests must inspect coefficient identity after round-trip at the width boundary (99/100), with multiple variables and successive objects, rather than checking stream success alone.

## Current workflow and recommendation

The recent 72 MeV COF/MATCH failure was caused by unresolved field-interpolation crossings. These findings have different triggers. Current MATCH obtains `ClosedOrbitOptics` directly from COF, builds a first-order transverse TPS map and writes numeric JSON. Its single-lattice example does not consume the inconsistent owner accessor, multiply by an aliased coefficient or serialize high exponents. This assessment is based on call-site inspection, not a claim that the defects are harmless throughout OPALX.

Agree that ownership consistency blocks merging. Recommend fixing the three small TPS defects separately as well: they have explicit counterexamples and bounded remedies, and do not require a truncation-policy redesign or modernization. Prioritize ownership, scalar aliasing, filter provenance, then stream delimiters. No fix has been applied during this audit.

The reviewer reports 174 passing SERIAL CTest entries, including MPI, with a scratch workaround for an existing `SetStatistics` comparator build error and an optional map benchmark skip. This is not a claim of a clean unmodified SERIAL build. It also does not contradict the separately validated MATCH OpenMP suite of 188 targets. The reported comparator issue is outside these four findings and was not reproduced or modified in this audit.

## Reproduction

Use `/Users/adelmann/.venv-h6/bin/python build_repros.py` from this directory. It reuses configured compile/link commands from the existing MATCH build. The TPS probe compiles the reviewed PR headers; the ownership probe uses the MATCH C++ fixture and built libraries whose relevant source files match the PR exactly. No source-tree configuration is changed. Run binaries through the existing launcher with `OMP_NUM_THREADS=2 OMP_PROC_BIND=false`, `mpiexec -n 1|2 --oversubscribe --bind-to none`; select `--gtest_filter=OrbitThreaderTest.Review6085264970TwoPublishedSharedBeamlines` for `owner_repro`.

The ownership diagnostic deliberately asserts that the defect is present; its GTest PASS means reproduction, not correction. Logs: `tps-repro.log`, `owner-rank1.log`, `owner-rank2.log`, `build.log`. These focused diagnostics do not replace regression tests for a future implementation. No full unit suite was rerun for this read-only audit.
