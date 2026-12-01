# Prefix and bounds hierarchy optimisation: completed LUMI comparison

Hierarchy time decreased from about 150.4 to 3.36 s per nominal turn, including
the ordered host prefix and its data transfers. The measured total runtime
decreased 11.6–12.6% in the three unchanged short PRAB profiles. All local/HIP
tests and all RF, retention and longitudinal gates passed.

## Design and numerical contract

The instrumented baseline used one GPU team for the complete hierarchy phase:
a serial prefix loop, followed by every bounds-tree level in that team's
threads. The profile measured this at about 92% of Geometry.

A general parallel prefix scan would reassociate the arc-length additions.
The implementation instead retains their increasing-segment order: the segment
kernel writes the same device-computed lengths into reusable contiguous storage,
a synchronous copy brings them to reusable HostSpace storage, the host computes
the ordered exclusive prefix, and another copy returns it to the device. A
device kernel stores those prefixes in the existing geometry table. The PRAB
path transfers 256 KiB each way per rank per solve; the two buffers consume
16 bytes per segment in total. They are allocated only when the segment count
changes. No prefix or bounds are cached across path/frame changes.

Independent bounds nodes now use a device-wide range kernel for each tree level.
All kernels use the same execution-space instance, ordering children before
parents without an inter-block barrier inside a kernel. Each node retains the
original left/right min/max expression. The existing completed-work fence makes
the complete geometry available before particle projection.

This changes execution placement and GPU scheduling. It preserves the segment
arithmetic, floating-point prefix addition order, bounds, nearest-segment search,
tie breaking, units, boundary conditions and MPI operation order. No public API
or numerical tolerance was changed. The existing five finer timers and their
boundaries remain in place, so the new hierarchy timing includes both transfers,
the CPU sum and all device levels.

Only four tracked files changed relative to the instrumented baseline:
`FFT2D5Algorithm.cpp`, `FFT2D5Algorithm.h`, `TestFFT2D5Algorithm.cpp` and the
SpaceCharge test README. Other user edits were preserved. The isolated diff is
`optimisation-only.patch`. Changes remain uncommitted; no push was performed.

## Timings

Values are native timing.dat Wall max divided by 1.2500481521083027 nominal turns.
Each cell shows instrumented baseline → optimised, in seconds per nominal turn.

| Emittance (π mm mrad) | Hierarchy | Geometry | Steady solver | Total mainTimer | Total time reduction |
|---:|---:|---:|---:|---:|---:|
| 50 | 150.634 → 3.361 | 162.954 → 16.151 | 323.988 → 175.193 | 1216.753 → 1063.959 | 12.56% |
| 70 | 150.394 → 3.377 | 163.754 → 16.591 | 326.867 → 178.873 | 1223.953 → 1075.159 | 12.16% |
| 90 | 150.154 → 3.339 | 163.674 → 17.095 | 320.948 → 177.913 | 1209.553 → 1069.559 | 11.57% |

Hierarchy speedup is 44.5–45.0x; Geometry speedup 9.57–10.09x; solver speedup
1.80–1.85x. The total speedup is 1.13–1.14x. These are one measurement per
emittance, not repeated-run confidence intervals. The unchanged smoke inputs
write statistics and step information every step; production uses cadence 1000.
Startup, warmup and diagnostics are included in mainTimer. First physical solve
has its own timer, while geometry children include that first call. Native
timers are inclusive and per-rank maxima are not additive.

The [comparison figure](analysis/results/geometry-profile/baseline-comparison.pdf),
[timing table](analysis/results/geometry-profile/timing-comparison.csv),
[finer phase table](analysis/results/geometry-profile/geometry-phases.csv)
and [complete native timers](analysis/results/geometry-profile/all-timers.csv)
retain the full measurements. The Geometry accounting residual is informational:
adding independent child rank maxima need not reproduce a parent's rank maximum.
An inherited one-percent check on that non-additive residual was removed from
postprocessing; all physics acceptance criteria and C++ exact comparisons remain
unchanged.

## Beam diagnostics versus the instrumented baseline

All three cases retained all 131072 particles. All final particle IDs and final
times match. Both RF-gap and longitudinal checks passed the same tolerances as
the baseline. The largest absolute turn-one differences across all cases are:

| Quantity | Largest difference |
|---|---:|
| rms bunch length | 2.01e-12 m |
| rms kinetic-energy spread | 8.64e-11 MeV |
| Fitted gap voltage | 4.33e-7 kV (0.000433 V) |

The full statistics series was compared for all 49 columns and all 22854 rows
per case. The maximum transverse/longitudinal rms-position and rms-momentum or
emittance discrepancy, normalised by that reference column's maximum magnitude,
is below 2.32e-11; the dE column's corresponding value is 3.53e-10. The largest
relative difference over every column is 4.30e-8 for a near-zero mean_y signal,
whose absolute difference is 2.89e-14 in native units.

Final coordinates and momenta were compared after sorting by ID. They are not
bitwise identical: the maximum RMS discrepancy divided by the baseline particle
standard deviation is 2.24e-9. The full individual-particle extrema and 95th
percentiles are retained, rather than hidden behind an allclose threshold.
No additional cross-build numerical acceptance tolerance was introduced.

See the [beam comparison](analysis/results/geometry-profile/beam-diagnostic-comparison.csv),
[matched-particle comparison](analysis/results/geometry-profile/matched-particle-comparison.csv),
[statistics comparison](analysis/results/geometry-profile/statistics-comparison.csv)
and [full report](analysis/results/geometry-profile/comparison-summary.json).
The existing C++ geometry oracles still require exact equality: the tiny
full-tracking differences do not represent a relaxation of those oracles.

## Tests and frozen setup

Local OpenMP and LUMI HIP builds both passed the same five-launch matrix:
Algorithm and Numerics on one rank, and Parallel on 1, 2 and 4 ranks. Algorithm
now has 13 tests, including exact prefix, bounds, nearest-segment and coordinate
checks against independent serial-device/exhaustive oracles. The new
`LargeHierarchyAndRepeatedPrefixMatchSerialDeviceExactly` checks every geometry
entry and bounds node at 32768 and 32769 segments, padded leaves, repeated
zero-length segments and repeated buffer reuse. The existing direct-convolution
field and migration/tag-wrap tests remain unchanged. One MPI-only Numerics check
is expected to skip on one rank. Formatting and `git diff --check` passed.

The 22 input/data files are byte-identical to the instrumented baseline. Each
short run uses 22854 steps at 20 ps, two MPI ranks/two GPUs, seven CPUs per rank,
OMP_NUM_THREADS=1, batch size 128 and unchanged GPU binding/MPICH settings. The
KV beam, 131072 macroparticles, 300 MeV, two 60 kV gaps, 0.6 MeV rms energy
spread, 1.5 m initial rms bunch length, MAX_Y_POWER=5 and 128x128x763 full-ring
mesh are unchanged. This is approximately 128 longitudinal cells across the
bunch. No new production or tune-analysis runs were submitted.

| Stage | 50 | 70 | 90 |
|---|---:|---:|---:|
| Instrumented baseline profile | 24138014 | 24138015 | 24138016 |
| Optimised profile | 24139066 | 24139067 | 24139068 |

GPU build/tests: 24138927. Validation/profile/comparison: 24139069.
Optimised source fingerprint:
`980f86b3097116e2bb24f8e753debb279453b60c7b196117aa46274ead532cd5`.
GPU executable SHA256:
`2b431d7d5c1536af516df77df537fe13a8728b222961951907ac8524a8195793`.
The reference executable/source remain unchanged in the separate
`geometry-89288ced6-20261129` root.

LUMI root:

```text
/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/hierarchy-opt-89288ced6-20261129
```

Native timing files are under `emittance-E/outputs/smok-JOB/timing.dat`; result
tables and figures are under `analysis/results/geometry-profile`.

All 71 collected evidence hashes and 24 producer result hashes were verified.
The reference smoke JSON matches its earlier local copy. The collection includes
18 raw-data SHA256 references for the six runs' HDF5, statistics and native timing
files, while the large datasets remain on LUMI. The evidence archive SHA256 is
`fee7b4c123001c0e95ec48e6cc71c08685172cf1a2dc92e57c12f5113ac85123`.
The comparison figure was visually inspected.

## Reproduce postprocessing

On a LUMI compute allocation, in the root above:

```bash
module load cray-python/3.11.7
export PYTHONPATH="$PWD/analysis:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR=/tmp/prab-hierarchy-opt-mpl
sha256sum --check workflow.sha256
python validate_outputs.py smok 24139066 24139067 24139068
python analyse_profile.py 24139066 24139067 24139068
python compare_profiles.py 24139066 24139067 24139068
```

`analysis.sbatch` records the full batch environment. `prepare_workflow.py`,
`stage_remote.py` and `submit_profiles.py` preserve the isolated staging and
submission procedure. Tracking uses direct srun and native timing.dat, with no
timing wrapper or timing.json dependency.
