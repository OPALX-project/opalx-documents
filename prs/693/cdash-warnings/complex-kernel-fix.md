# Complex kernel mismatch fix — 2026-11-26

Working checkout: `/Users/adelmann/git/opalx-tps`, based on `9c134924d`.
Committed and pushed as `2a2fb95e7952bff34feb8d43c2fad286ca033185` to PR693 on 2026-11-26. Remote branch and PR head verified; working tree clean. No iterator or dependency source edits.

## Result and scalar policy

Complex numerical Vector/Matrix operations now use `Kokkos::complex<float/double>`.
The shared `LinearAlgebraScalar` concept excludes `std::complex`, and class-body
assertions on Vector/Matrix reject unsupported instantiations with a direct
instruction to use Kokkos::complex. Class-body assertions preserve the unconstrained
forward declarations used by host TPS coefficient types. No reinterpret casts,
implicit storage conversion, relaxed constexpr flags or warning suppressions were
introduced. Callers convert host std::complex values explicitly when entering the
linear algebra API. Existing host Tps<std::complex> arithmetic/elementary-function
checks remain in the suite and pass; generic array storage is unrestricted.

Scalar finiteness/pivot/norm validation in LinearSolve uses ADL `abs`, so both
ordinary real types and Kokkos complex types use the correct magnitude operation.
The real solver's thresholds and numerical algorithm are unchanged.

## Preserved mathematics and regression checks

- Bilinear dot: sum x_i*y_i, without conjugation. For x=(1+2i,-3+4i) and
  y=(2-i,5+2i), result=-19+17i; Hermitian dot would instead give -7-31i.
- Euclidean norm: sqrt(sum |x_i|^2)=sqrt(30); it is not sqrt(x*x).
- Scaled norm: sqrt(sum |d_i*x_i|^2), including complex weights.
- Matrix multiplication/GEMV and ordinary transpose retain their nonconjugating
  conventions. LU transpose solves use A^T, not A^H.
- Existing custom-main regression now checks float and double complex dot/norm,
  scaling, axpy, empty vectors, matrix/matrix and matrix/vector products, transpose,
  pivoted LU normal/transpose vector and multiple-RHS solves, inverse, determinant,
  infinity norm and input-copy preservation, against explicit analytic values.
- New float/double comparisons use 64 machine epsilons for small roundoff in the
  two-dimensional examples; existing real-test tolerances were not changed.
- Additional OPALX integration regression checks complex dot/norm on one/two ranks.
- Four explicit negative compilations (Vector/Matrix, std::complex<float/double>)
  all reject with the intended diagnostics. Static type-policy checks are also
  part of the regression source.
- The Kokkos linear-algebra regression promotes NVCC diagnostics
  20011/20013/20014/20015 to errors, guarded by NVIDIA's diagnostic-pragma macro.
  This makes a reintroduced host-only complex call fail future CUDA compilation.
  See [NVIDIA's diagnostic pragma documentation](https://docs.nvidia.com/cuda/cuda-compiler-driver-nvcc/).

## Validation

- Focused regressions: 3/3 passing (linear algebra and integration on one/two ranks).
- Complete OpenMP build and 173/173 CTest cases pass, including all MPI cases.
- TPS Doxygen: zero warnings; new scalar policy includes a tested numerical snippet.
- Root clang-format and git whitespace checks pass; diff reviewed.
- Normal CTest registration and MPI launch commands are unchanged.

**CI validation completed:** local checks used Clang21/OpenMP on macOS. Existing
CUDA/GH200 and HIP/MI300 CI pipelines now report success for the pushed SHA.
GH200 Debug and one-/four-rank Release configurations each pass173 tests;
all42 complex host/device diagnostics are eliminated. The guarded CUDA diagnostic
errors compiled successfully. Remaining diagnostics are unrelated SpaceCharge,
unchanged iterator and IPPL policy warnings. See after-2a2fb95e7/warning-followup.md
and its raw build records for evidence.

Changed source files: src/tps/KernelScalar.hpp (new), Algebra/Vector.h,
Algebra/Matrix.h, LinearSolve.hpp, unit_tests/tps/kokkos_linear_algebra.cpp and
unit_tests/tps/TestTPSIntegration.cpp. Source API docs were updated in place.
Detailed test logs and rejected-type diagnostics are beside this report.
