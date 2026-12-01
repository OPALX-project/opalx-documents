# Generality audit of the five uncommitted PR693 fixes

26 November 2026. No OPALX source/test edits during this audit. The five original patches remain uncommitted at baseline fa1671564. This audit supersedes any implication that passing the original173 entries alone makes the changes ready to commit.

> Status update: both gaps are now fixed and validated. See [generality-results.md](generality-results.md). The findings below describe the earlier state; historical probe failures are preserved in generality-audit-before/.

## Findings requiring work

### P1: filter interval handling is not general

Location: /Users/adelmann/git/opalx-tps/src/tps/Algebra/Tps.hpp:198–210.

The scalar order-zero fix is mathematically general for that coefficient; it is not hardcoded to x² at2. However, the surrounding filter algorithm does not intersect both endpoints with the component's stored degree before obtaining pointers. A retained-variable constant (degree0) filtered to orders4..5 should project to zero. With a cold seven-variable cache, this currently throws from getSize(3). After another object grows that shared cache, the same request instead computes copy begin120, end1, allocation1. Executing this reversed/out-of-bounds std::copy range would be undefined behavior. The audit deliberately inspected those warm-cache bounds without executing the unsafe copy.

The defect predates these patches, but extending the low-bound fix without auditing the whole projection contract left it unresolved. It also affects Vps::filter on mixed-degree components: a range may be valid for the vector while lying completely above one component's degree.

Recommendation: define accepted bounds, validate before allocation, intersect the requested interval with the stored degree, and return a correctly typed/variable-preserving zero for an empty intersection. Only copy a proven valid coefficient interval. Add cold/warm cache, reversed/negative-bound policy, constant/retained-variable constant and heterogeneous vector cases. Own temporary representations with RAII while any validation/allocation can throw; the existing raw allocation before getSize can leak on an exception.

### P2: the append guard relies on an unenforced ownership invariant

Location: /Users/adelmann/git/opalx-tps/src/Elements/OpalBeamline.h:186–188; ownership path in OpalBeamline.cpp:223–226.

`!transferMapPass_m` does not universally imply that all runtime elements have no map attachments. OpalBeamline is implicitly copyable; its ElementList stores shared_ptr<ElementBase>. merge() also inserts shared owners without emptying its source. Publishing a pass in one copy changes the shared elements' attachment vectors without installing a pass in the other copy.

Confirmed scenario: construct A with one drift; copy A to B before publishing maps; calculate/publish a valid owned pass in B. A has no pass but its shared drift has an attachment. Appending to A now skips invalidation and leaves that old attachment in place. The previous unconditional clear did invalidate it. This is an uncovered regression introduced by the proposed performance guard, not merely a theoretical invalid input. Existing TestDeviceExternalField already uses OpalBeamline copy construction, and ParallelTracker uses merge(), so eliminating sharing needs a compatibility audit.

Recommendation: make copy/merge and map-attachment ownership explicit. Keep the cheap no-map append path only where absence of attachments is guaranteed. A conservative alias-aware invalidation policy is one option; independent/deep-cloned occurrences or lattice-scoped attachment ownership are alternatives. Add copy-before-publication, merge aliasing, publication/clear and append tests. Do not restore an unconditional scan for ordinary construction as the permanent solution.

## Assessment of the other fixes

- Sparse stream order/storage: general root fix. maxOrd is set only together with allocation at construction and copied with the representation; it is no longer lowered independently by the reader. No dependence on declared degree3, linear highest term, variable count or coefficient value. Tests sample1/2/6 variables, zero/constant/linear sparse patterns. Further useful coverage: finite truncation metadata and generated sparse coefficient patterns. This is a storage/metadata fix, not a new guarantee of bit-exact coefficient serialization (the existing writer uses14 decimal places).
- Vps::truncate: general root fix. Returns the computed per-component projection for arbitrary dimensions/components rather than the input. Tests cover orders0/1/2/3, mixed polynomial/scalar components, metadata and nonmutation. Its valid truncate(0..n) path does not request the unsafe nonzero-lower-bound interval found above; Vps::filter does. Empty-vector invalid-argument policy would benefit from explicit documentation/tests.
- Enge::setConfig: general at its documented setter boundary. The existing invalidation routine resets cached coefficients and all derivative index views, independent of coefficient count or derivative order. Other owned coefficient/index setters already invalidate; lambda/x0 are refreshed during cache preparation. The regression forces the mirrored path on CPU and compares multiple derivative orders against an independent replacement model. It does not make mutation concurrent with evaluation safe; that is explicitly excluded.
- Enge ownership limitation: getConfig() returns mutable, shallow Kokkos Views, and one constructor also accepts externally owned mutable Views. External in-place modifications can bypass all setters, leaving copied GPU host mirrors stale. No production caller violating this policy was found in this audit. Define/document borrowed configurations as read-only, or enforce immutable/versioned updates before claiming universal cache coherence. This is an API-boundary concern, not a failure of the setConfig invalidation itself.

## Evidence and validation status

Isolated probes were compiled against the current libopalx using the configured TestOrbitThreader toolchain. They did not edit or register tests in the checkout. The original CTest launch prefixes were reused for one and two ranks.

- `generality-audit/TestOrbitThreader.log`: both audit cases FAIL as expected, confirming the gaps.
- `generality-audit/TestTransferMapStorageMPI.log`: both cases FAIL on both ranks.
- `generality-audit/commands.json`: exact commands and return codes.
- `generality-audit/generality-probe.cpp`: generated C++ probe, including safe inspection of warm-cache bounds.
- `generality-audit.py`: reproducible build/run script. Deliberately does not execute the unsafe copy; no ASan was required.

The original173/173 passing suite remains valid evidence for its existing cases, but is insufficient to establish these broader contracts. No full suite rerun was needed during this read-only source audit. Recommendation: revise filtering and invalidation ownership and extend coverage before committing. No commits/pushes/review replies.
