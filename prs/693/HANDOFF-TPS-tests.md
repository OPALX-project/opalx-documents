Goal: strengthen TPS scalar algebra coverage using independent analytic coefficient oracles.
Target: opalx-tps, as confirmed by user. Preserve all pre-existing working-tree edits.
References: https://zhanghe9704.github.io/tpsa/ (operator/function inventory),
https://github.com/dacelib/dace-tutorials (DA examples),
https://github.com/bmad-sim/GTPSA.jl/tree/main/test (reference test suite),
https://arxiv.org/abs/2006.09686 (accelerator examples).
Design: three focused test groups, coefficient checks rather than small-point evaluations;
shifted elementary functions through cubic order; independent bivariate arithmetic and calculus.
Changed files: unit_tests/tps/comprehensive_algebra.cpp, unit_tests/tps/CMakeLists.txt.
Validation: pending. Next: implement, build and run TPS suite; review diff.
Completed: three new GoogleTest cases; registered custom-main executable; coverage/references
recorded in unit_tests/tps/COMPREHENSIVE_TESTS.md.
Build: cmake configure and tps_comprehensive_algebra target succeeded (OpenMP).
Tests: OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp -L tps
--output-on-failure: 36/36 passed, including single/two-rank integration.
Initial test-helper failure: pow(u,0) returns a dimensionless scalar; fixed oracle reader
to read its constant coefficient by integer index. No production changes needed.
Diff reviewed; git diff --check passed. Existing executables used for other regressions.
Limitations: cubic bivariate real-coefficient checks; GPU/sanitizers not run.
Next: user review. No commit or push performed.
