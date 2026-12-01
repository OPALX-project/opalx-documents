# PR #693 latest-branch validation — 2026-11-26

Requested: update ~/git/opalx-tps to PR #693's latest branch, rebuild, run all unit tests.

Verified current PR head f8ac635389152f906f0df022978e6a834e671ba0 on branch692-add-tps-based-map-tracking-and-analysis-linear-migration-nonlinear-maps-and-split-operator-space-charge. The checkout was already at this revision when the task began; fetch and git pull --ff-only confirmed Already up to date. This includes codex/pr693-host-enge and ca7f4c45d's AMD warning cleanup. Verified the PR head again after testing; it remains the same.

Reused build_openmp's existing Clang21.1.8 Release/OpenMP configuration and private patched Kokkos Kernels source override. Configured with cmake -S . -B build_openmp, built with cmake --build build_openmp -j4, and ran OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j2. Existing MPI launcher configuration retained.

Configure and build succeeded without warning/error diagnostics in their logs. All173/173CTest registrations passed, including all35TPS registrations, Enge tests, host RF tests and registered multi-rank tests. Runtime65.62s. Full logs saved alongside this report.

No source edits, commits or pushes made. Working tree clean and local HEAD matches PR head. This is local Release/OpenMP validation; no GPU execution was performed in this task.
