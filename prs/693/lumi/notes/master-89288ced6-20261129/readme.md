# PRAB baseline from merged master

Prepared 29 November 2026. No LUMI job is submitted by preparation.

Location:
`/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/master-89288ced6-20261129`

The existing PRAB cases, outputs and old executable are unchanged. This directory
contains frozen copies of all 22 input files from the completed RF benchmark.
Their hashes match the previous request; production inputs, metadata, lattice
and particles also match jobs 24065128/24065129/24065130.

## Source and local checks

- OPALX master: `89288ced694b96d0f50e71c69469f49ae57264e3`, plus the preserved local
  changes and the exact MPI global-count test correction.
- IPPL: `78651d0ba01a831333bf515cf37c2349a2511135`, with the pre-existing
  count-exchange/timer-fence patch. The old local IPPL tree remains unchanged.
  The old 3.4 cache and the 3.5 release lack the moving-source P3M constructor
  required by merged OPALX; this pinned master supplies it.
- OPALX, IPPL and Kokkos Kernels source snapshots, patches and per-file hashes
  are included. `source-provenance.json` defines the source fingerprint.
- Local OpenMP Release build and all 13 test launches pass: seven suites on one
  rank, plus distributed FFT2D5, solver factory and beam-moment suites on two and
  four ranks. That is 318 rank-local test instances. Migration covers both count
  modes, timer fences disabled, uneven/empty ranks and 5205 updates per mode.
- One existing bunch-test expectation assumed one rank while creating particles
  on every rank. Its integer global-count oracle now includes the rank count;
  no numerical tolerance or production physics was changed.

The old executable used different OPALX/IPPL revisions. Its RF times
1200/1192/1185 s/turn are contextual references. This new executable establishes
the baseline for subsequent optimisation with the same source/dependency pins.

## Exact simulation and allocation

Use the unchanged 50,70,90 pi mm mrad input files. Each has 131072 particles,
300 MeV, two 60 kV gaps, 0.6 MeV rms kinetic-energy spread, Gaussian sigma_s=1.5 m,
4-sigma cut, energy-dependent zero-current KV launch, MAX_Y_POWER=5,
FFT2D5 ORIGINAL, longitudinal self-fields off, 128x128x763 full-ring cells
(approximately 128 across the initial bunch), and DT=0.02 ns.

Production uses 182825 steps, approximately ten reference turns, with
STATDUMPFREQ=STEPINFOFQ=1000. The original smoke input uses 22854 steps, about
1.25 turns, and diagnostic cadence 1. Use smokes for the physics gate, rather
than comparing their runtime directly with the production timing.

Tracking uses one LUMI-G node, two MPI ranks/two GPUs, seven CPUs per rank,
OMP_NUM_THREADS=1, --2D5BatchSize 128 and the same GPU binding/MPICH settings as
the earlier RF runs. `srun` invokes OPALX directly. There is no timing wrapper
and no timing.json dependency.

## Build, validate and run

From this directory:

```sh
sbatch build.sbatch
```

The HIP/GFX90A build job uses four GPUs for its 1/2/4-rank validation matrix.
It checks source hashes and shared dependency pins, builds the executable and
seven test targets, then publishes `bin/opalx` and `build-validation.json` only
after all checks pass. Tracking jobs refuse an unvalidated or changed binary.
The configure script reuses the known reference LAPACK and matching Kokkos/
heFFTe sources; `verify_dependencies.py` checks their pins/library hashes.

Once `build-validation.json` is PASS:

```sh
sbatch run.sbatch 50 smok
sbatch run.sbatch 70 smok
sbatch run.sbatch 90 smok
```

Record the returned job IDs. After completion, validate both RF gaps, all
particles, longitudinal phase space and the input/binary snapshots:

```sh
module load cray-python/3.11.7
export PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps
python validate_outputs.py smok JOB50 JOB70 JOB90
```

The physics checker reuses the existing RF smoke checks and engineering
tolerances, with the baseline directory/executable. Its figures and summaries
go under `analysis/results/smok`. A PASS `smoke-validation.json` for the same
binary/source is required by each production job:

```sh
sbatch run.sbatch 50 prod
sbatch run.sbatch 70 prod
sbatch run.sbatch 90 prod
```

After production completes:

```sh
python validate_outputs.py prod JOB50 JOB70 JOB90
```

This checks fixed particle count, IDs, finite final phase space, physical
duration, statistics and input snapshots. It writes `baseline-results.json`
and `baseline-timing.csv` from native timing.dat. Reports include mainTimer
seconds/turn, first-solve seconds, and accumulated steady-solver/Poisson/
migration seconds per nominal turn. Timers are inclusive/nested and must not
be added. Main timing includes startup and diagnostics; it excludes external
srun launch overhead. The parser includes names with a single padding dot.

The full station output is retained for a subsequent full-record NAFF analysis;
this preparation does not run tracking or change the existing tune results.
