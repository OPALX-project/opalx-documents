# GCC13 iterator warning investigation — 2026-11-26

## Finding

The exact CDash diagnostic is reproducible with **GCC13.5.0 on Linux ARM64**,
using the actual current `modern_storage.cpp`, production TPS iterator/header code
and Kokkos headers. It is emitted at SliceIterator.h:214 (`++position`), with a
note at line204 (the compound equality test), in libstdc++'s unguarded insertion
sort reached through the four-row column ranges::sort check.

The smaller static-array reproducer does not trigger the warning with GCC13.5
or the earlier GCC15.2 check. Reproducing the real source was therefore essential.

## Controlled compiler experiments

| Experiment | Overflow warning | Runtime result |
|---|---|---|
| `original-O0` | no | compile only |
| `original-O1` | no | compile only |
| `original-O2` | yes | compile only |
| `original-O3` | yes | compile only |
| `original-fno-inline` | no | compile only |
| `original-fno-tree-vrp` | no | compile only |
| `original-fno-strict-overflow` | yes | compile only |
| `position-first-O3` | yes | compile only |
| `std-sort-O3` | yes | compile only |
| `stress-original-O3` | no | pass |
| `stress-original-ubsan` | no | pass |
| `stress-position-first-O3` | no | pass |
| `stress-position-first-ubsan` | no | pass |

All compiles succeed; the warning is enabled and remains a warning for diagnosis.
No suppression or optimizer changes were applied to production targets.

The diagnostic appears at O2/O3 and disappears if inlining or tree value-range
propagation is disabled. Disabling strict-overflow assumptions does not remove
it. Replacing ranges::sort with plain std::sort also warns, so it is not specific
to the ranges wrapper. Reordering the primitive equality checks, with identical
boolean semantics, does not remove it either; that variant is rejected as a fix.

## Runtime checks

The actual original SliceIterator passes **2040 cases at O3**, and the same
2040 cases with UBSan at O2 and immediate failure on any sanitizer diagnostic.
No errors are reported. Coverage includes:

- Sizes 0,1,2,3,4,7,15,16,17,31,32,33,63,64,65,127,257.
- Strides -7,-3,-1,1,3,7.
- Twenty reproducible patterns per size/stride: descending, ascending and seeded
  duplicate-containing random data (seed693).
- Sorted values compared to a contiguous std::sort oracle; every unselected
  storage element is checked unchanged; iterator distance and identity checked.

The equivalent equality-order variant passes the same checks, but it does not
solve the warning and is not part of the production patch.

## Interpretation and next step

**No runtime iterator defect has been reproduced.** The warning's dependence on
inlining/value-range propagation and its report of overflow after roughly 2^63
iterations in a four-element sort point to a GCC13 optimizer diagnostic. This is
an inference, not a proof that all iterator uses are safe or that the warning is
formally a false positive. The first experiment merely compiled the full original
Kokkos test; runtime stress isolates the actual iterator without Kokkos allocation.

Leave the iterator implementation and existing ranges-compatibility test intact.
The next useful step is a smaller reproducer that retains this compiler behavior,
then check newer GCC and consider an upstream GCC report. Avoid changing index
signedness, removing origin/stride checks, weakening global warnings, or adding
an overflow check on every increment solely to silence this unconfirmed issue.

## Reproduction and environment

Image: `gcc:13.5.0`, Linux ARM64. Downloaded multi-platform repository digest:
`sha256:6b7aa27743857764f28ca2b8f85f197268f9e50dbd72da08da2e427c1dd2273b`.
Platform manifest digest:
`sha256:4b7dec7edbee1a8fa73502fb4fa17634d1a71d2afd0ec3ccaae1372b9d2d28c3`.
Compiler version is saved in compiler-version.txt. The compile-only experiment
reuses generated headers from the existing OpenMP build, with Linux GCC13 native
compilation flags; it does not link macOS binaries.

```sh
docker run --rm --network none --platform linux/arm64 \
  --mount type=bind,source=/Users/adelmann/git/opalx-tps,target=/src,readonly \
  --mount type=bind,source=/Users/adelmann/git/ippl/build_openmp/_deps/kokkos-src,target=/deps/kokkos,readonly \
  --mount type=bind,source=/Users/adelmann/git/ippl/build_openmp/_deps/kokkoskernels-src,target=/deps/kernels,readonly \
  --mount type=bind,source=/Users/adelmann/git/opalx-documents/prs/693/cdash-warnings/gcc13,target=/results \
  --entrypoint python3 \
  gcc:13.5.0@sha256:6b7aa27743857764f28ca2b8f85f197268f9e50dbd72da08da2e427c1dd2273b \
  /results/optimizer_experiments.py
```

The scripts, exact translated compiler command, raw compiler logs, runtime logs
and JSON results are saved in this directory. All containers used for this task
have exited and were removed automatically. Production SliceIterator.h and
modern_storage.cpp remain untouched.
