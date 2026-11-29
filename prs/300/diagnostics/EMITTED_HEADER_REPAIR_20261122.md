# EMITTEDFROMFILE header compatibility repair

22 November 2026. Implemented, validated, committed and pushed as `924d62767`
to `origin/271-implement-interation-point-element`. Documentation relocation
and these external notes remain uncommitted; they are not part of that code commit.
Source base: `4231c717f`. All paths and commands below refer to
`/Users/adelmann/git/opalx-beambeam`, not this document directory.

## Failure and repair

The reported Zen2/OpenMP CI run used code `4231c717f` and regression-tests-x
`8fdc4502e2cac74f0bd13ba871d2a5023d80a59a`. All 149 unit-test entries passed,
but three emitted-file cases aborted at the header check. Their valid old-OPAL
input has a particle count followed by an uncommented, unit-annotated header:

```text
4096
x [m] px [betax gamma] y [m] py [betay gamma] t [s] pz [betaz gamma] Bin Number
```

The detector treated every whitespace token as a unique column name; repeated
unit tokens such as `[m]` caused rejection. Prior unit coverage tested a
commented annotated header without a count, not this failing combination.

The repair strips balanced square-bracket annotations before recognizing and
mapping header names. They are labels, not columns or unit-conversion requests.
Legacy `x px y py t pz [bin]` rows retain positional interpretation, time
negation/recentering and bin-derived emission windows. Explicit
`x y z px py pz birth_time` rows retain name-based mapping and exact birth times;
`t` remains the time alias when `z` is present. Count/comment variants and
case-insensitive names work. Duplicate actual column names are rejected,
including named comment headers that must not silently fall back to legacy rows.

No field/tracking kernel, source model, physical unit, MPI ordering, device data
movement, tolerance or stored numerical reference changed. Work is confined to
host-side parsing, Doxygen, tests/CMake and a reproducible diagnostic runner.

## Regression coverage

Four added gtests cover:

- Unit-annotated legacy headers with/without a count and with/without `#`,
  including `Bin Number`, bin timing, normalized momenta and fractional half drift.
- Reordered, unit-annotated explicit timed headers under the same combinations,
  preserving coordinates, emission-source offsets, exact births and fractional dt.
- Duplicate columns, incomplete headers and malformed bracket annotations.
- Duplicate explicit comment headers without a count: no accidental legacy fallback.

Both new valid-format tests failed against the old parser before repair.
The final full emission suite has 14 passing tests on each of 1 and 2 MPI ranks.
A persistent `TestEmittedFromFileMPI2` CTest entry now covers this path.
Six relevant CTest entries pass: FromFile, EmittedFromFile, EmittedFromFileMPI2,
BeamBeamFieldServices, BeamBeamFieldServicesMPI2 and WitnessDeletionMPI2.

## Exact affected-case reruns

Inputs came from the CI test revision above, not the older local regression
checkout. Only the three affected directories were extracted from its GitHub
archive. Archive SHA256:
`e692583a89cf801b1133863717a5100901633943cd51b71f2d8e11fbb48bba71`.
Original decks, maps and particle rows were preserved and hashed by the runner.

| Case | n1 runtime [s] | n2 runtime [s] | Final particles, both ranks | Result |
| --- | ---: | ---: | ---: | --- |
| Dist-emittedfromfile | 0.88 | 0.40 | 4096 | Completes, finite statistics |
| AWAGun-1-emittedfromfile | 2.52 | 1.90 | 4096 | Completes, finite statistics |
| AWAGun-binned-p3m-emittedfromfile | 13.45 | 7.09 | 4083 | Completes, finite statistics |

These are GCC15.2/Kokkos SERIAL MPI runs, OMP1, with `--info 4` and explicit
oversubscription/no binding. The AppleClang `build_openmp` attempt is blocked
by the existing `std::less<SetStatistics>` error in `LossDataSink.h`, not by
this parser. No local OpenMP or new accelerator validation is claimed.

Dist final reference differences are below 3e-17 for the checked phase-space
moments. The open-solver AWA final values are close to its reference. The P3M
case still has final reference differences (for example rms_ps about 0.017).
Completion is not a claim that the remote CI avg/last comparator passes:
the local runner reports final-value differences without reimplementing that
comparator or relaxing any tolerance.

To isolate this from parsing, the saved pre-repair GCC executable ran the P3M
case with only its header replaced by canonical `x px y py t pz bin`.
All 98 saved times match the repaired/original-header runs. Every checked
physics statistic is exactly equal on one rank; on two ranks differences
are roundoff (max energy difference 3.55e-15 MeV, rms_ps 4.58e-16).
The stored-reference discrepancy therefore predates this header repair.
The old executable is `tmp/cutoff-validation-20261122/reference/opalx-before-cutoff`,
SHA256 `5ce041a6c1be6ac496a3a813c82ee218f125354b1d7abaa146ac253e42e6a243`;
its build provenance is retained in that directory's parent.
The separate SwissFEL booster rms_ps CI failure is not a header-read failure
and has not been changed by this work.

## Reproduction and outputs

```sh
cd /Users/adelmann/git/opalx-beambeam
cmake --build build_gcc --target opalx_exe TestEmittedFromFile TestEmittedFromFileMPI2 -j4
PRTE_MCA_rmaps_default_mapping_policy=slot:OVERSUBSCRIBE \
PRTE_MCA_hwloc_default_binding_policy=none \
ctest --test-dir build_gcc -R '^Test(EmittedFromFile(MPI2)?|FromFile|BeamBeamFieldServices(MPI2)?|WitnessDeletionMPI2)$' --output-on-failure
```

Runner: `sandbox/header-parser-regression-20261122/run.py`. Exact fixtures stay
in its `fixtures/` directory, outputs in `runs/repaired-final/n{1,2}/CASE/`.
Each run retains `opalx.log`, inputs, H5/SDDS, `manifest.json` and
`final_reference_differences.csv`; `runs/repaired-final/summary.json` inventories
the six runs. Run a new label (existing results are never overwritten):

```sh
~/.venv-h6/bin/python sandbox/header-parser-regression-20261122/run.py \
  --opalx build_gcc/src/opalx --label NEW_LABEL --ranks 1 2
~/.venv-h6/bin/python sandbox/header-parser-regression-20261122/run.py \
  --opalx tmp/cutoff-validation-20261122/reference/opalx-before-cutoff \
  --canonical-header --cases AWAGun-binned-p3m-emittedfromfile --label NEW_OLD_CONTROL
~/.venv-h6/bin/python sandbox/header-parser-regression-20261122/run.py \
  --compare sandbox/header-parser-regression-20261122/runs/old-parser-p3m-control \
            sandbox/header-parser-regression-20261122/runs/repaired-final
```

The control comparison is saved as `runs/repaired-final/old_binary_comparison.json`.
Pre-repair reproduction remains in `/tmp/opalx-pr300-header-MKs7Fp/` (original
header fails on n1/n2; canonical header completes). Build/unit logs are under
`/tmp/pr300-header-*`. Formatting and whitespace checks pass. The code repair
is pushed; documentation changes remain local.
