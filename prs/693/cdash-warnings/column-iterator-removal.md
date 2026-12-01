# TPS column iterator removal — 2026-11-26

Removal commit: `630f881766d8a50b99d801daebddeaba9c9ffc35`.
Separate signedness commit: `276d460c03e45fda2d894402a7384a1e1125fd55`.
Both commits were pushed to PR693 on 2026-11-26 at the user’s explicit request.
Remote branch and PR head verified at the removal commit; working tree clean.

## Scope and reason

Deleted SliceIterator and ConstSliceIterator, their public header, Array2D column
iterator aliases, col_begin/col_end, getColumn, putColumn and swapColumns. Repository
usage inspection found no production callers outside those legacy helper methods;
remaining users were tests. Existing TPS matrix kernels already use Kokkos views.
This intentionally removes a public legacy API, with no compatibility shim, as
agreed with the user. Existing row access/helpers and checked element indexing stay.

The former ranges::sort check and iterator-only tests were removed with the API.
That sort instantiated the GCC13 optimizer warning. Removing the unused facility
avoids its diagnostic without suppressing warnings or changing index signedness
inside the iterator. No conclusion about a formally proven GCC false positive is
needed for this cleanup. Solver mathematics and numerical tolerances are unchanged.

## Supported column access

```cpp
auto column = Kokkos::subview(array.view(), Kokkos::ALL(), c);
```

Columns of the row-major array are strided, not generally contiguous. Use
Kokkos::deep_copy for transfers and appropriate Kokkos kernels for arithmetic.
Subviews borrow the array allocation and do not extend its lifetime; finish use
before owner assignment or destruction. A subview from a const array exposes
read-only elements. Validate the column index before constructing a subview:
Kokkos view bounds checks depend on its build configuration and do not provide
Array2D's explicit CLRangeError behavior. Direct Array2D indexed access remains
checked. These rules and a tested snippet are documented in Array2D's Doxygen.

## Tests and validation

- Replaced tps.column_iterators with tps.column_views. The total remains173 CTest
  registrations, including35 TPS-labelled cases.
- New checks cover zero/single/multiple-row shapes, first/interior/final columns,
  mutable/const access, stride, independent column copies, aliasing and unchanged
  neighbouring columns. Existing array bounds, row and storage checks remain.
- Focused tests3/3 pass; full OpenMP build and173/173 tests pass, including MPI.
- GCC13.5LinuxARM64 compiles updated modern_storage and column_views with
  -Werror=aggressive-loop-optimizations. Both pass; no original warning remains.
  Logs/results are in gcc13/removal-*. The production runtime checks were run
  with the existing Clang21/OpenMP build; this GCC check is compile-only.
- TPS Doxygen0warnings; root clang-format and whitespace checks pass; diff reviewed.
- The removal commit message records rationale, removed API, replacement idiom,
  borrowing/bounds behavior, test changes and validation explicitly.

The signedness commit separately records the size_t loop and bounded conversion
for the16-plane FFT2D5 test oracle; its test passes on1/2/4ranks and the translation
unit passes an explicit -Werror=sign-compare check.

No dependency, production solver, test launcher or warning suppression changes.
