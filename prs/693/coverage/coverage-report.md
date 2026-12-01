# TPS line and branch coverage — 2026-11-25

Measured commit: `9c134924defb5b7a87186cce3d2c26c343790637` in
`/Users/adelmann/git/opalx-tps`.

**Line coverage: 95.68% (2082/2176 mapped lines).**
**Branch coverage: 85.61% (791/924 mapped true/false outcomes).**
There are 94 uncovered mapped lines and 133 uncovered branch outcomes.

All 36 instrumented CTest runs passed: the existing 35 TPS-labelled registrations
plus the complete `TestOrbitThreader` executable. One- and two-rank launch commands,
arguments and working directories are preserved from the configured OPALX build.
These registrations include repeated tests and are not 36 independent algorithms.
Forty-one process profiles were collected. The latest ordinary full-suite run was
173/173; this coverage run intentionally measures the 36 relevant registrations.

## Scope and method

- LLVM/Clang 21.1.8, OpenMP, macOS arm64; CUDA/HIP are not measured.
- Source-based coverage with `-O0 -g -fprofile-instr-generate -fcoverage-mapping`.
  The baseline Release definitions, including `NDEBUG`, remain in effect.
- All TPS library objects and all seven OPALX library objects whose dependency files
  include TPS headers were recompiled, along with the selected test objects.
  External dependencies and other OPALX objects were reused without instrumentation.
  The exact nine library source paths and test launch commands are in
  `measurement-metadata.json`.
- Instrumented copies of the two archives and test binaries live in
  `/Users/adelmann/git/opalx-tps/build_tps_coverage_emitted`. The ordinary build,
  source files and tests were not changed.
- Report scope is exactly `src/tps`; test code, OPALX callers, standard-library code
  and external dependencies are excluded from the reported denominator.
- Profiles are separated by module and process (`%m-%p`) and then merged.
- A first trial revealed zero-hash dummy mappings for unused inline definitions;
  aggregation order changed the MapContext result. That trial is rejected.
  The accepted coverage build uses `-femit-all-decls`, exclusively for measurement.
  It has **zero profile-matching warnings**, and reversing the complete binary list
  yields identical per-file and overall coverage summaries. Validation details are
  in the build directory's `logs/mapping-validation.log`.

### Interpretation limit: uninstantiated templates

These are percentages of LLVM-mapped code, not proof that every public TPS
operation is tested. Templates never instantiated do not contribute their bodies
to the denominator. In particular, the mapped elementary-function bodies have
100% line coverage, but `pow`, `tan`, `sec`, `csc` and `tanh` are absent from the
mapping and remain untested. The two unmapped headers, `tps.hpp` and
`Algebra/TpsSubstitution.h`, contain umbrella includes and a data-only record,
respectively; they have no explicit executable function bodies.

Branch coverage counts outcomes of source conditions. It is not MC/DC, exhaustive
path coverage, numerical-accuracy coverage, or a substitute for independent
coefficient-level mathematical checks. See the
[LLVM coverage definitions](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html).

## Per-file results

| File | Lines hit / mapped | Line coverage | Branch outcomes hit / mapped | Branch coverage |
|---|---:|---:|---:|---:|
| `Algebra/Array1D.h` | 80/80 | 100.00% | 25/28 | 89.29% |
| `Algebra/Array2D.h` | 174/178 | 97.75% | 101/110 | 91.82% |
| `Algebra/Matrix.h` | 78/82 | 95.12% | 7/12 | 58.33% |
| `Algebra/SliceIterator.h` | 124/130 | 95.38% | 18/28 | 64.29% |
| `Algebra/Tps.h` | 42/42 | 100.00% | 0/0 | — |
| `Algebra/Tps.hpp` | 603/663 | 90.95% | 187/244 | 76.64% |
| `Algebra/TpsData.cpp` | 140/142 | 98.59% | 59/60 | 98.33% |
| `Algebra/TpsData.h` | 18/18 | 100.00% | 14/14 | 100.00% |
| `Algebra/TpsMath.h` | 97/97 | 100.00% | 27/28 | 96.43% |
| `Algebra/TpsMonomial.cpp` | 42/42 | 100.00% | 21/22 | 95.45% |
| `Algebra/TpsMonomial.h` | 4/4 | 100.00% | 0/0 | — |
| `Algebra/Vector.h` | 29/29 | 100.00% | 3/6 | 50.00% |
| `Algebra/Vps.h` | 12/12 | 100.00% | 0/0 | — |
| `Algebra/Vps.hpp` | 68/71 | 95.77% | 25/28 | 89.29% |
| `Algebra/VpsMap.h` | 110/116 | 94.83% | 57/62 | 91.94% |
| `DeviceMap.hpp` | 67/67 | 100.00% | 37/40 | 92.50% |
| `HostStorage.hpp` | 24/24 | 100.00% | 6/8 | 75.00% |
| `LinearSolve.hpp` | 79/81 | 97.53% | 42/48 | 87.50% |
| `Map.hpp` | 126/128 | 98.44% | 62/68 | 91.18% |
| `MapContext.hpp` | 74/78 | 94.87% | 75/92 | 81.52% |
| `PreparedMap.hpp` | 91/92 | 98.91% | 25/26 | 96.15% |

## Concrete gaps

1. **Elementary-function API:** add coefficient-level oracles for the five absent
   functions above, including negative/zero integer powers and domain/pole cases.
2. **Core scalar algebra:** `Algebra/Tps.hpp` accounts for 60 of the 94 uncovered
   lines and 57 of the 133 uncovered branch outcomes. Examples include unary minus,
   scalar comparison, constant-series addition/subtraction paths, and dimension or
   malformed-header rejection. All uncovered mapped lines are listed in
   `uncovered-lines.csv`; the mapped functions for unary minus and scalar equality
   receive no runtime calls in this test selection.
3. **Validation branches:** dimension mismatch paths in Matrix and ordinary LU
   solves; incompatible vector component dimensions; remaining MapContext checks
   for nonfinite time, momentum units and canonical-pair coverage.
4. **Iterators:** the mutable slice iterator's three-way comparison is instantiated
   but never executed. Current iterator arithmetic and traversal tests do not cover
   this comparison path.
5. **Expensive or intentional limits:** PreparedMap's excessive-monomial guard and
   the process-lifetime cache destructor are uncovered. Avoid allocating enormous
   maps merely to increase the percentage; design a bounded test seam if needed.

No numerical tolerances were changed, no new numerical tests were added, and
no source changes were committed or pushed for this measurement.

## Reproduce

Use the OPALX Python environment and an already built/configured baseline. The
output directory must be new; existing coverage data are never silently reused.

```sh
/Users/adelmann/.venv-h6/bin/python \
  /Users/adelmann/git/opalx-documents/prs/693/coverage/measure_tps_coverage.py \
  --repo /Users/adelmann/git/opalx-tps \
  --baseline build_openmp --output build_tps_coverage_repeat
```

The driver compiles, links, runs the existing CTest launch commands, merges
profiles, exports LLVM JSON/LCOV/HTML, checks mapping diagnostics and aggregation
order, and saves CSV summaries next to this report. To validate/summarize an
existing measurement without rerunning tests:

```sh
/Users/adelmann/.venv-h6/bin/python \
  /Users/adelmann/git/opalx-documents/prs/693/coverage/summarize_tps_coverage.py \
  --build /Users/adelmann/git/opalx-tps/build_tps_coverage_emitted
```

## Artifacts

- `coverage-by-file.csv`: per-file numerical results.
- `uncovered-lines.csv`: all 94 uncovered mapped lines with their source text.
- `coverage-summary.json`: exact totals and validation metadata.
- `llvm-coverage-summary.txt`: LLVM's original table.
- `coverage-tests.log`: complete instrumented CTest results.
- `measurement-metadata.json`: commit, flags, library source files and actual tests.
- [Annotated HTML report](/Users/adelmann/git/opalx-tps/build_tps_coverage_emitted/reports/html/index.html).
- Raw profiles, merged profile, JSON/LCOV exports, commands and compile/link logs
  remain in the isolated coverage build directory.
