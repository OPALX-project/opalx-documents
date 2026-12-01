# AMD unused-diagnostic cleanup — 2026-11-26

Implemented locally in /Users/adelmann/git/opalx-tps on the existing PR #693 branch, based on a813732ef4f994631cced384fd8ddade790601ca. User authorized fixes, then confirmed working location. No commit or push requested/performed for this cleanup. Three intended files: src/Algorithms/TrackReferenceStep.h, cmake/TPSDependencies.cmake, new cmake/KokkosKernelsWorkarounds.cmake.

## RF host adapter

Added [[maybe_unused]] to the20 HostPolicy parameters used exclusively inside KOKKOS_IF_ON_HOST. A Doxygen comment explains why HIP's device pass removes those uses. Method signatures/types, host callback bodies, device aborts, event ordering and arithmetic are otherwise unchanged. No global warning switches were introduced.

verify_device_branch.py compiles the actual original and patched headers with the device-side macro branches selected, using real build include/compiler settings and -Werror=unused-parameter. The original produces20 parameter errors and the patched header passes. This is a native Clang preprocessor-branch compilation check, not an actual HIP compile or GPU run. The normal host callbacks remain exercised by existing TestRFEventStep, TestRFEventStepMPI and TestTrackReferenceStep tests.

## Kokkos Kernels source cleanup

The tracked configure-time workaround removes only the unused A0 subview declaration from the known fetched5.2.0 Getrf device implementation. It preserves the separate host-recursive implementation's used A0. Exact pre/post SHA256 hashes limit edits to the reviewed header. Applying the cleanup twice does not rewrite the patched file; modified/unknown headers, absent source trees and installed packages are untouched. A result-hash check runs before file writing. The function is called for both TPS-fetched Kernels and an already-present target fetched by IPPL. Installed package headers are never patched; these require a package containing the upstream correction if affected.

No solver algorithms, runtime checks, precision or pivot behavior changed. The cleanup removes a local unused view construction only. The small source-only workaround can be retired when the chosen upstream release incorporates it. It does not publish an upstream issue or PR.

The existing local build pointed to a shared source tree under /Users/adelmann/git/ippl/build_openmp/_deps. To protect other checkouts, copied that source privately to build_openmp/_deps/kokkoskernels-opalx-src and changed only this build's FETCHCONTENT_SOURCE_DIR_KOKKOSKERNELS override. The build now uses this private copy. Shared header remains pristine with SHA c690e58f602d2aa944fd24cd5abbd627b5ccaa6c32030c6ebec04aea1d4b9e47; the private patched SHA is651292ba7aa5ed59f8d187539ec2b7947b2468bfce4e10dcd2dbebb62630759f. Original CMake cache is saved as CMakeCache-before.txt; retain the private copy while this build uses it.

## Validation

- Seven standalone CMake fixture checks pass: pristine cleanup, already-patched idempotence (including preserved old mtime), unknown modified header unchanged, missing source, empty source, installed target unchanged, IPPL-provided fetched target patched. validate_workaround.py and logs/results reproduce these checks on private copies of the real header.
- Forced instantiation of the actual Getrf device-compatible implementation using real unmanaged HostSpace views: original header reproduces unused A0 as an error; patched header passes -Werror=unused-variable. This is native Clang compilation, not HIP execution; commands and logs are in getrf-device-implementation-results.json and associated files.
- Real project configure applies the cleanup to the private source. Full Clang Release/OpenMP rebuild succeeds with no warning/error diagnostics in build.log.
- Full **173/173 CTest registrations pass** in72.37s, including all35TPS registrations, TestRFEventStep, TestRFEventStepMPI, TestTrackReferenceStep and the existing MPI tests. Established CTest/MPI launcher options retained. No numerical tolerances or test timeouts changed.
- Root clang-format, git diff --check and final diff review pass.

Actual ROCm/HIP and CUDA validation remain for CI after publication. The previous MI300 diagnostics reached the50-record capture cap; future CI may expose messages that were beyond that cap. The source cleanup is intentionally restricted to the reviewed header and should not be represented as a fix for arbitrary installed or modified Kokkos versions.

Publication update: committed and pushed with explicit authorization as `ca7f4c45d43fce2172e7eff6861d7ccf046875e9` to PR #693. PR head verified; working tree clean.
