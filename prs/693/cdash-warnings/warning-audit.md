# PR693 CDash warning investigation — 2026-11-26

The dashboard's latest testing day is 2026-11-25. This audit selects the newest
PR693 run per backend/configuration (build directory `build-9c134924-*`) and
compares it with the latest master run on that same dashboard day
(`build-0c85c512-*`). All nine latest PR693 configurations/rank variants report
173 passing tests, zero failures/not-run tests, and zero build errors.

## Recorded counts

| Backend / configuration | PR693 | master | Interpretation |
|---|---:|---:|---|
| GH200 Release | 46 | 2 | 42 CUDA complex diagnostics, one iterator warning plus one note, two existing SpaceCharge warnings |
| GH200 Debug | 44 | 2 | 42 CUDA complex diagnostics and the same two existing SpaceCharge warnings |
| OpenMP Release | 50 | 50 | Includes iterator warning/note; count reaches CTest's default warning-record limit |
| OpenMP Debug | 14 | 14 | Existing OPALX warning families in the captured records |
| MI300 Release | 50 | 50 | Includes upstream Getrf unused-local warning and two instantiation notes |
| MI300 Debug | 50 | 50 | Same Getrf family |

Counts are CDash warning records, not unique defects. The service also records
some compiler notes as warning entries. CTest's default maximum is 50; therefore
identical totals of 50 cannot establish that a PR introduced no warnings. No
custom warning-limit override was found in the checked-out repository.

## 1. CUDA complex scalar mismatch — fix in TPS

Source: [GH200 Release](https://my.cdash.org/builds/4638587/build) and
[GH200 Debug](https://my.cdash.org/builds/4638592/build).

42 recorded diagnostics per configuration, NVCC #20011/#20013/#20014/#20015.
The instantiation stacks point through `src/tps/Algebra/Vector.h` and `Matrix.h`
to complex dot product, norm and GEMM calls in
`unit_tests/tps/kokkos_linear_algebra.cpp`. These instantiate Kokkos kernels
annotated for both host and device execution with `std::complex<double>`.
That standard-library type supplies host-only functions. HostSpace selects memory
location; it does not remove device annotations from the instantiated kernels.
KokkosKernels' `InnerProductSpaceTraits<std::complex<T>>` explicitly documents
this CUDA restriction and leaves its norm/dot functions host-only.

Recommended direction: use Kokkos::complex for Kokkos-facing linear algebra,
with explicit conversion where host std::complex is needed. Decide/enforce the
supported complex scalar type at the algebra API boundary rather than merely
changing tests to hide unsupported instantiations. Preserve the bilinear dot
product (no conjugation) and Euclidean norm (with conjugation) semantics.
Do not apply a global NVCC diagnostic suppression or assume relaxed constexpr
fixes the non-constexpr host-only norm calls.

Required checks for a fix: complex dot, norm, matrix products, scaling/addition,
transpose and supported solve paths; float/double complex where supported;
CUDA compilation with the offending diagnostics treated as errors; ordinary
OpenMP tests and actual GH200/MI300 CI. These device-compiler checks cannot be
replaced by a successful macOS host build.

## 2. Iterator optimizer diagnostic — investigate with matching compiler

[OpenMP Release](https://my.cdash.org/builds/4638531/build) and GH200 Release
report `-Waggressive-loop-optimizations` at SliceIterator.h:214 (`++position`),
plus a note at line 204 (iterator equality). The stack comes from GCC 13.5
libstdc++'s unguarded insertion-sort optimization, instantiated by the four-row
column `std::ranges::sort` check at modern_storage.cpp:122.

The stated overflow iteration is 9223372036854775791; it is not evidence that
this four-element test actually iterated that many times. The existing run passes.
A reduced example using the actual iterator, four strided elements and ranges::sort
compiled at -O3 and passed locally with GCC 15.2, without a warning. This does not
reproduce the GCC 13.5 environment, so the audit does NOT yet conclude that the
warning is a proven false positive or that iterator overflow safety is verified.
Keep the existing ranges compatibility test. Reproduce under GCC 13.5 and test
optimized sorting across sizes around libstdc++'s small-sort threshold, including
strided columns, before choosing an iterator implementation change.

The reduced example and the empty successful GCC15 build log are saved here.
Local command (working directory /Users/adelmann/git/opalx-tps):

```sh
/opt/homebrew/bin/g++-15 -std=c++20 -O3 -Wall -Wextra \
  -Waggressive-loop-optimizations -Isrc \
  -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX26.2.sdk \
  /Users/adelmann/git/opalx-documents/prs/693/cdash-warnings/slice-warning-repro.cpp \
  src/Utilities/CLRangeError.cpp src/Utilities/ArithmeticError.cpp \
  src/Utilities/OpalException.cpp -o /tmp/opalx-slice-warning-repro
/tmp/opalx-slice-warning-repro
```

## 3. MI300 Getrf warning — dependency code exposed by TPS

[MI300 Release](https://my.cdash.org/builds/4638545/build) and
[Debug](https://my.cdash.org/builds/4638548/build) show unused local `A0` at
KokkosBatched_Getrf_Serial_Internal.hpp:207. The instantiation chain reaches
TPS LinearSolve.hpp:31. This is one upstream warning plus two compiler notes,
not three independent TPS defects. `A0` is constructed but not subsequently used
in the fetched implementation. Address through a verified upstream fix or a
narrow dependency patch; changing TPS's solver or suppressing unused-variable
warnings globally is unnecessary.

## 4. Existing warnings

- Two SpaceCharge diagnostics on GH200 are also present on master:
  `TestFFT2D5Parallel.cpp:152` signed/unsigned comparison and
  `TestFFT2D5Numerics.cpp:629` unused `expectPotential` helper.
- GH200 has one configure warning in both PR693 and master:
  fetched IPPL CMakeLists.txt:14 selects deprecated CMP0155 OLD behavior.
  Root OPALX already avoids this policy behavior; the outstanding occurrence
  belongs to IPPL. Source:
  [configure log](https://my.cdash.org/builds/4638587/configure).
- Other captured OpenMP/MI300 warnings concern existing OPALX code. Matching
  aggregate totals alone cannot establish complete equivalence because of the
  50-record cap.

## Evidence and status

Raw GraphQL responses for twelve representative builds and both GH200 configure
logs are saved beside this report. `warning-inventory.csv` preserves every captured
record and diagnostic; `warning-families.csv` groups the records. The dashboard
JSON preserves the build/test counts and latest-run selection evidence.

No production source files, tests, CMake settings or launcher patterns were changed.
No commit or push was made. Priority: resolve TPS complex-kernel type handling,
then pin down the GCC13 iterator diagnostic; handle the upstream warnings separately.
