# MATCH review cleanup — completed locally

Working tree: `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`.
Baseline: `53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e`. No commits or pushes for this cleanup.
All task Markdown and evidence are in this directory.

All seven findings have implementations and regression tests:

- 1 + 5: COF/MATCH share protected atomic JSON publication in `Utilities/ResultJson.cpp`. Input/CALL aliases, symlinks/hard links, creation permissions, replacement mode/group, long basenames, cleanup tested.
- 2: Solver-owned lazy emission gate preserves PIC behavior; instantaneous KV bypasses MINBINEMITTED. Positive-current unresolved transverse covariance raises an error. Four-particle independent force check, empty/collinear populations, and empty MPI ranks tested.
- 3: `ClosedOrbitInitialState.cpp` encodes ordered native COF lattice configuration. Capture at COF; compare at TRACK and RUN before allocation. Covers nested placement, geometry, apertures, all magnetic coefficients, bend profiles, FFA fringe models and named registry bindings, cyclotron scale/coils/map identity. Plain-memory immutable map tokens are pinned by snapshots without retaining Kokkos grids. Cloning unchanged occurrences passes; same-name edits fail; fresh COF/MATCH passes; map reload ownership tested. New field models/parameters must extend the encoding. Immutable field maps retain the existing cache/reload contract.
- 4: CanonicalModes6D and finite-bunch transport moved to `unit_tests/Algorithms/support`, linked only in test support. Coasting reference slicing/chart APIs retained. Production nm check finds zero prototype symbols; install manifest excludes the prototype header.
- 6: KV solution returns fresh accepted diagnostics; MATCH no longer repeats that eigensolve or phase ordering. NS and reversed-plane-order checks added. MPI broadcasts the returned emittances.
- 7: Prepared sampling value owns validated covariance/projection/KV factor/reference momentum. TRACK prepares once before allocation; sampler copies the factor. Gaussian and KV draws remain distinct. Equilibrated Cholesky may change roundoff; force model, shell law, seeds and sampling kernels are unchanged.

Validation completed:

- Release full suite: **211/211 pass**, including MPI, **78.23 s** wall time.
- Same prior 59 MATCH-related targets all pass; maximum Release **3.87357 s**.
- Release final incremental build: no warnings/errors.
- Earlier focused stages passed (6 writer, 20 diagnostics, 12 sampling, 10 population targets).
- First lattice/prototype focused run had one new fixture setting a fringe integral to its existing default (.5). Fixed the test to change it to .6; full Release passes. Raw failed log retained.
- `git diff --check` passes, modified/new C++ files formatted.
- Release `LastTest.log`, JUnit and timings archived. Do not run a new CTest invocation (even --show-only) before archiving its LastTest log.

Final status: all seven fixes, both full suites, final diff review and native smoke validation are complete. Read RESULTS.md; the full source inventory and hashes are in tested-source-sha256.json. No task jobs remain. Build configurations were reconfigured sequentially because a shared source revision header is generated.

Remaining work: none for this local cleanup; await review before committing/pushing. Tolerances, timeout and MPI launch patterns unchanged. No ASan (deferred); CUDA/HIP not locally validated. Keep overlaps deferred. Do not commit/push without a new instruction.

Debug full suite COMPLETE:211/211 pass incl MPI,280.77s. Same59 MATCH targets all below30s, maximum25.9905s finite-bunch MPI. Two unrelated existing targets exceed30: FFT2D5Numerics70.4246s and CartesianPIC3DAlgorithms (see debug-timings.csv). Both pass; left unchanged. Final builds warning-free; full diff review done. Smoke first attempt reached normal tracking but explicit TURNS overrode MAXSTEPS; stopped only task launchers63377/63378 usingSIGINT. Logs preserved. Smoke input copies now MAXSTEPS1 and explicitTURNSremoved; original rings inputs unchanged. Fresh bounded smoke sessions running (see next tool results), one/tworanks,1000A256particles. No further source changes after tested-source manifest. Need final smoke results, final RESULTS report, final SHA/diff check; no commits/push.

FINISHED: Both full suites211/211 pass; all59MATCH targets<30s. One/two-rank bounded native DBA smoke exits0, GlobalTrackStep1/TIME1.25e-11; COF/MATCHJSONbyte-identical. Read RESULTS.md for complete scientific summary and two unrelated existing Debug targets>30s. Source SHA manifest verified unchanged; all diff reviewed/formatted, git diff --check passes; no commits/pushes. No task jobs remain running. Final response should state all7implemented, tests, timings, uncommitted status and link RESULTS.md.
