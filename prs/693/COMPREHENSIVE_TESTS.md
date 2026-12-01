# Scalar TPS coefficient tests

`comprehensive_algebra.cpp` adds three GoogleTest cases, registered as
`tps.comprehensive_algebra` using the standard OPALX launcher.

- Arithmetic: bivariate addition, subtraction, truncated convolution, division,
  compound assignments, scalar operands on both sides, self-subtraction,
  self-division, and copy preservation.
- Elementary functions: all 12 public TpsMath functions (including positive,
  negative, and zero integer powers), about the nonzero constant 0.7.
  For `f(0.7+x+2y)`, independently supplied analytic derivatives determine every
  coefficient: `[x^i y^j] = f^(i+j)(0.7) 2^j/(i! j!)` through total degree three.
- Calculus: both partial derivatives, integrals, variable multiplication, and a
  mixed second derivative, checked directly using exponent rules.

The mixed coefficient tolerance is `5e-13 * (1 + abs(expected))`, allowing
roundoff in double-precision reciprocal and transcendental computations.
Arithmetic uses binary-exact input coefficients. Existing tolerances are unchanged.
The fixture restores the global truncation order after every case.

Research references (consulted 2026-11-26):

- [cppTPSA/pyTPSA](https://zhanghe9704.github.io/tpsa/): operator and function inventory.
- [DACE tutorials](https://github.com/dacelib/dace-tutorials): DA example projects.
- [GTPSA.jl tests](https://github.com/bmad-sim/GTPSA.jl/tree/main/test): reference suite.
- [Simple Linear and Nonlinear Examples of TPSA](https://arxiv.org/abs/2006.09686): accelerator examples using PTC.

These references motivate coverage; the new tests use analytic formulas and do
not require external libraries or copied source code. They supplement existing
order/dimension, domain-error, map, storage, and integration regressions; they do
not claim exhaustive coverage of every TPS API, coefficient type, or backend.

Validation on the local OpenMP build:

```sh
cmake --build build_openmp --target tps_comprehensive_algebra -j 4
OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp -L tps --output-on-failure
```

All 36 TPS-labelled CTest tests passed, including TestTPSIntegration and
TestTPSIntegrationMPI (two ranks). Only the new target was rebuilt; other suite
executables came from the existing build. GPU and sanitizer runs were not performed.
