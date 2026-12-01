# OPAL TPS

C++20 differential algebra for dense multivariate Taylor series and accelerator
maps. C++20 matches the current OPALX build; C++23 is also tested. There is no
C++21 language standard. Version 0.2 uses namespace `tps` and prefixed headers
throughout, so its classes and exceptions coexist with OPALX's own utilities.
The old global API is intentionally not retained.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DTPS_BUILD_DOCS=ON
cmake --build build -j 4
ctest --test-dir build --output-on-failure
cmake --build build --target tps_docs
cmake --install build --prefix /your/install/prefix
```

The documentation entry point is `build/docs/html/index.html`. The mathematical
source is [docs/mathematics.dox](docs/mathematics.dox); it defines coefficients,
truncation, elementary functions, differentiation and map composition, with
rendered equations and a compiled drift/kick example. Doxygen builds fail on
warnings. HTML equations use MathJax (browser network access required for the
configured external MathJax script).

## Use from OPALX

```cmake
find_package(TPS CONFIG REQUIRED)
target_link_libraries(your_target PRIVATE TPS::tps)
```

Alternatively use `add_subdirectory`; the target does not modify the parent's
language standard or enable TPS tests by default when used as a subproject.
It requires CMake 3.24 and advertises `cxx_std_20`; consumers may select C++23.
The library is position independent and supports static/shared CMake builds.
TPS now depends on Kokkos and Kokkos Kernels 5.2 or newer. It reuses existing
`Kokkos::kokkos`/`Kokkos::kokkoskernels` targets when embedded in OPALX/IPPL;
otherwise it finds configured packages and falls back to the same release-based
FetchContent strategy. There is no MPI dependency. The algebra/cache layer uses
HostSpace; the prepared-map layer supplies a device-callable primitive, while
full batch scheduling remains an integration task. OPALX coordinate and reference
adapters remain separate work.

```cpp
#include <tps/tps.hpp>
using Series = tps::Tps<double>;
Series::setGlobalTruncOrder(5);
auto x = Series::makeVariable(6, 0);
auto f = tps::exp(x);
```

To run collision tests against real OPALX headers and exception implementations,
configure `-DTPS_OPALX_SOURCE_DIR=/path/to/opalx`. Both include orders are
compiled and the two exception families are linked and exercised together. This
is a boundary integration test, not a full OPALX tracking build or physics check.
Install to a fresh prefix when migrating: old global headers are no longer used
or installed, but CMake does not remove stale files from an existing prefix.

## Current mathematical and safety contracts

- Coefficients multiply monomials directly: they are derivatives divided by the
  multi-index factorial. Truncation is by total degree.
- Global `EXACT` permits finite polynomial degree growth. Taylor functions resolve
  a finite limit from explicit/global/representation precision, otherwise the
  input's stored maximum order; scalar constants use zero. Negative orders throw.
- TPS brackets never expand storage. Integer and monomial accesses are checked;
  monomial dimensions must match. Explicit setters can grow storage. Scalar
  results have zero variables: use `[0]` or an empty monomial for their constant.
- Generic array indexing is checked, including both subscripts of `a[r][c]`.
  `Array2D` returns a checked row view; `row_begin` explicitly supplies a raw pointer.
  Invalid dimensions and overflowing table sizes are rejected before allocation.
- The fixed monomial cache supports 1..99 variables (zero denotes scalar storage).
  Zero-order tables initialize correctly even in a fresh process.
- Column iterators hold a fixed origin, stride and logical position, so end does
  not form an out-of-bounds pointer. Directly constructed endpoints must share
  origin/stride; use `begin+count` or `(origin,stride,count)` for end. They now
  satisfy the C++20 random-access iterator concept. Dereference still requires
  a valid element; offsets must be representable and iterators must remain live.
- TPS coefficient vectors construct/destruct and align the actual coefficient
  type, replacing the historical `sizeof(double)` raw allocator. Copy-on-write
  remains; references must not survive storage replacement or later sharing.
  Generic arrays own Kokkos HostSpace storage, and copying/resize commits after
  successful allocation/copy. Taylor temporary vectors clean up on exceptions.
- `Series::taylor(std::span<const T>)` evaluates supplied normalized coefficients
  in the zero-constant part of a series, with checked span length.
- Algebra errors in `<tps/Error.hpp>` derive from `tps::Error`, itself a
  `std::runtime_error`; `where()` identifies the operation. Map validation uses
  standard exceptions, and kernel evaluation returns `EvaluationStatus`; no global exception names
  are exported. Namespace and iterator/storage layout changes require rebuilding.

## Validation and remaining limits

Tests cover existing numerical identities and safety regressions, plus selected
complex/nested arithmetic, over-aligned nontrivial coefficients, destruction,
array copy-failure rollback, iterator concepts/ranges algorithms, and the drift /
quadratic kick example. The absolute tolerance 2e-13 is unchanged for the small
low-order numerical cases; it is not an accuracy guarantee for arbitrary inputs.

Global truncation and mutable cache state are not thread-safe. Raw pointers and
iterator dereference retain caller range/lifetime requirements. Large
representable requests can exhaust memory. Cache rebuilding and some compound
algebra operations lack a strong exception guarantee on arbitrary failures.
Not all functions support every coefficient type: real-domain comparisons in
sqrt/log exclude general complex arguments. Benchmarks have not yet been run.

## Historical baseline

`baseline/` is preserved byte-for-byte from OPALX revision
`1c440f70a1c85aa4bfc20d415fbf3725144a5e98`, before removal of
`src/Classic/Algebra` in `fa9762368190ea2caf9098347c5d85b86808013f` (2023-06-18).
License: GPLv3 according to the original notice; see LICENSE and
baseline/Copyright.readme. Source notices remain preserved.

```sh
cmake -S . -B build-baseline -DTPS_USE_BASELINE=ON
cmake --build build-baseline -j 4
ctest --test-dir build-baseline --output-on-failure
~/.venv-h6/bin/python tools/check_substitution_fix.py
```

Only the explicit historical build marks the two original multiplication /
substitution defects as expected failures. Unsafe new regressions are not run
against it. It retains the global API and must not be mixed into the same
executable/install prefix as the working version.

The [OPALX workflow audit](docs/workflow-audit.md) records the cleanup, missing
construction/analysis/tracking APIs, and the status of map correctness findings.
The hand-written LU header is removed. Use `<tps/LinearSolve.hpp>` and
`tps::LUFactorization<T>` (`solve`, `inverse`), backed by pivoted Kokkos Getrf/Getrs.

## Context-bearing maps

Use `tps::Map<T>` with a validated `tps::MapContext` for new map code.
`PhaseSpaceChart` records coordinate names/units/scales, references, frame,
time/momentum normalization and canonical pair ordering. The API provides
`identityMap`, `compose(outer, inner, order)`, `composeSequence`, `evaluate`,
`jacobian` and lower-order projection. Composition checks exact chart joins,
order availability and duplicate segment traversal IDs. The default origin
policy rejects nonzero inner constants; explicitly select `storedPolynomial`
when that finite-polynomial operation is intended. Coordinates passed to
`evaluate` are local chart coordinates; metadata does not perform conversions.

See [examples/context_maps.cpp](examples/context_maps.cpp) and the generated
Doxygen context contract. Coefficients/context are immutable snapshots; legacy
scalar global precision is scoped/restored, while shared caches remain
non-thread-safe. The two audited rectangular-transform/Jacobian defects are
fixed and tested. Code remains standalone; no files have been moved into OPALX.

## Kokkos test bed and lifetime

The defaults match OPALX/IPPL's current Kokkos/Kokkos Kernels 5.2 releases.
Standalone backends are selected with `TPS_PLATFORMS` (default `SERIAL`):

```sh
cmake -S . -B build-serial -DTPS_PLATFORMS=SERIAL
cmake --build build-serial -j 4
ctest --test-dir build-serial --output-on-failure
# Use a compiler with OpenMP support and a separate build directory:
cmake -S . -B build-openmp -DTPS_PLATFORMS=OPENMP -DCMAKE_CXX_COMPILER=/path/to/compiler
```

`Kokkos_VERSION` and `KokkosKernels_VERSION` accept release tags or `git.tag/sha`,
as in IPPL. Installed packages use the usual `Kokkos_DIR` and `KokkosKernels_DIR`.
For offline source reuse, use the standard `FETCHCONTENT_SOURCE_DIR_KOKKOS` and
`FETCHCONTENT_SOURCE_DIR_KOKKOSKERNELS` overrides. When targets already exist,
TPS uses their backend configuration and never creates a second runtime.

Initialize Kokkos before creating nonempty TPS storage and destroy maps/arrays
before finalization. OPALX already owns this runtime; standalone programs use:

```cpp
int main() {
    Kokkos::ScopeGuard runtime;
    // construct and use TPS objects here
}
```

The library does not initialize/finalize Kokkos for the caller. Its static
monomial cache registers a finalize hook to release View allocations while the
runtime is active. A dedicated lifecycle regression checks this boundary.

`Kokkos::Array` stores fixed frame data; variable-order coefficients, scratch and
cache tables use Kokkos-owned HostSpace Views. Nested/nontrivial host objects are
constructed/destructed explicitly outside View allocation callbacks to avoid
nested-runtime deadlocks. Copies retain independent value semantics. Numeric
`view()` accessors are unmanaged, non-owning projections; do not retain them
across storage replacement or object destruction.

The old Matrix/Vector arithmetic and LU kernels are removed. Small host matrices
use Kokkos Kernels GEMM/GEMV, scaling, AXPY, dot/norm and pivoted factor/solve
operations. The checked wrappers preserve shape checking and value ownership.
`Matrix(r,c,value)` now fills all entries with value (the old implementation
ignored it and built an identity). Use `Matrix<T>::identity(n)` explicitly.
Vector dot remains bilinear; `euclidean_norm` uses the Hermitian magnitude for
complex inputs. No performance or GPU-map-evaluation claim follows from this
storage migration. Eigenanalysis remains a separate OPALX backend integration.

## Prepared single-particle evaluation

`tps::PreparedMap<float/double, ExecutionSpace>` converts a host `Map` into
immutable coefficient/monomial-plan Views in the selected memory space. Its
`device_view()` is the kernel-facing handle; chart metadata stays on the host.
Only active monomials and their required parents are retained and shared across
all outputs. Preparation uploads/fences its execution instance before returning.

Use `tps::evaluate_one(handle, input, output, workspace)` inside a Kokkos kernel.
`deviceSpan` adapts rank-one Views/subviews (including strided layouts) and fixed
Kokkos Arrays. The function allocates nothing, accesses no host caches/global
precision and throws no exceptions. Allocate `handle.workspace_size()` scalars
per concurrent evaluation before launch. Workspace must not overlap inputs or
outputs; input/output overlap is supported. Status codes report shape/workspace,
invalid-buffer and nonfinite-arithmetic failures, with output unchanged on error.
No physical aperture, error-bound or validity-region decision is implied.

See [examples/prepared_evaluation.cpp](examples/prepared_evaluation.cpp) and the
Doxygen prepared-map contract. `<tps/DeviceMap.hpp>` is independently usable by
device-facing code; `<tps/PreparedMap.hpp>` includes the host preparation API.
Keep handles and buffers alive until execution completes. The single-particle
primitive and CPU kernel tests are ready; GPU hardware validation, benchmark
claims and OPALX batch scheduling remain separate integration tasks.

## Code review and maintenance

The [critical code review](docs/code-review.md) records the cleanup and remaining
integration risks. `.clang-format` applies to the working library, examples and
tests; never format `baseline/`. Public headers are compiled independently during
test builds, in addition to the numerical and OPALX coexistence tests.
The obsolete working `Utilities/*.h` exception headers are replaced by
`<tps/Error.hpp>`; catch `tps::Error` for the algebra error family. `ClassicException`
and the unused `ArithmeticError` intermediate base are removed from the working API.
