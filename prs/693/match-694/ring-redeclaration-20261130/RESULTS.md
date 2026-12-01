# Identical RING redeclaration — implementation and validation

Working checkout: `/Users/adelmann/git/opalx-match`, branch `694-add-named-match-command-part1`, baseline `899ee1893f7ac387f01521e87c58e91342194002`. Committed and pushed as [9496cd90e9f9](https://github.com/OPALX-project/OPALX/commit/9496cd90e9f93688a25bca12f9a6b19baa3d9f0c). [Replied directly to Michail](https://github.com/OPALX-project/OPALX/pull/699#discussion_r4745963631) with the fix and full test results. Remote branch/PR head, committed source hashes, reply body and clean working tree were verified.

## Behavior and generality

An identical ring declaration after COF/MATCH must remain compatible with the retained result. Ring preparation clones each occurrence and assigns RING membership, recursively including members of nested LINEs. A new equal declaration instead starts with unprepared prototypes. Comparing this derived per-element flag incorrectly classified the declaration as a lattice edit.

`src/Algorithms/ClosedOrbitInitialState.cpp` now encodes topology only for the outer sequence, in `LatticeConfiguration::capture()`. Recursive element encoding excludes inherited membership. Keeping the outer topology is necessary for INITIALORBIT as well as MOMENTS: a RING changed into a LINE must still reject. This policy applies to all supported elements and nested beamlines, without a special-case bypass for a particular ring or comparison site.

The physical comparison remains exact and includes names/types, element order, geometry, coordinate transforms, placement/misalignment, apertures, magnetic coefficients, fringe models and immutable field-map identities. The existing explicit MOMENTS RING check is retained. No numerical calculation, public API, stored JSON schema, map ownership, physical units, tolerance, timeout or MPI launcher changes. No device kernel or MPI reduction changes. The signature is process-local and is not serialized as physics data.

`src/Algorithms/ClosedOrbitInitialState.h` documents which metadata is excluded and that the outer declaration topology remains significant.

## Regression coverage

`unit_tests/Track/TestMatchCmd.cpp` uses a real user Ring clone from the registered RING prototype. The old test-only exemplar could not be replaced in the object directory; the new fixture exercises the actual same-name replacement mechanism.

The extended native handoff regression saves unprepared prototypes before COF, obtains the zero-current MATCH, then replaces the ring with the same name and unchanged members. It checks lattice compatibility and successfully executes TRACK setup through an in-memory token stream ending in ENDTRACK. It does not execute RUN, allocate particles or read an input file. It still rejects removal of the root RING designation, dipole and pure quadrupole changes before allocation, changed higher multipoles and stale snapshots. Restoring values and rerunning fresh COF/MATCH retain their existing recovery coverage. The number of orbit solves is unchanged.

The new nested-ring regression independently constructs equal definitions with different occurrence ownership. It accepts comparisons before/after recursive preparation, rejects a nested quadrupole change and a root RING-to-LINE change, accepts restoration, and checks capture before preparation. It runs through the existing single-/two-rank TestMatchCmd targets; no CMake registration or launch change.

The nested test reproduces the original defect with the original encoder on both rank counts. Baseline development logs are retained. A fixture construction error and a misplaced fixture variable were corrected before final validation; final builds and tests use the source hashes in tested-source-sha256.json.

## Validation

| Configuration | Passed CTest targets | Two-rank targets | Full-suite time | TestMatchCmd / MPI |
|---|---:|---:|---:|---:|
| Release/OpenMP | 211/211 | 26 | 33.68 s | 1.13 / 0.76 s |
| Debug/OpenMP | 211/211 | 26 | 281.29 s | 4.47 / 4.10 s |

Seven unique pre-existing conditional GTest skips remain in each configuration; no CTest target or new regression skipped. The affected command targets are below 30 s. Two unrelated existing Debug targets exceed 30 s and pass: TestFFT2D5Numerics (66.68 s) and TestCartesianPIC3DAlgorithms (36.02 s). Their configuration is unchanged.

Clang 21.1.8/OpenMP, two threads per rank, standard CTest launcher and ctest -j8. Release build, focused TPS/optics Doxygen, clang-format dry-run/Werror and git diff --check pass with no warnings. Debug build also passed with no warnings. Full logs and JUnit are retained in this directory. collect_results.py verified the final source hashes, target counts, both new regression names, conditional skips, formatting and documentation checks. The final three-file diff was reviewed and archived as review.patch. No source changes followed validation.

CUDA/HIP/SYCL execution has not been performed locally. Overlap support, periodic dispersion and population-scale refinement remain outside this change. No one-turn particle-equilibrium result is inferred from a TRACK setup test.
