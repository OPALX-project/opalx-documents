# Completed geometry profile: instrumentation only

The finer timers are implemented and the three short LUMI profiles finished.
Hierarchy construction dominates: its arc-length prefix and bounds-tree work
take approximately 150.4 s per nominal turn, 92% of the instrumented Geometry
timer. First projection takes 6.92 s/turn and post-migration projection 5.80.
No geometry optimisation or new production run was performed.

## Measurements

All values use native timing.dat Wall max divided by the actual nominal turn
count, 1.2500481521083027. The inputs are the existing smoke decks byte for byte.

| Phase, s/nominal turn | 50 | 70 | 90 |
|---|---:|---:|---:|
| Path copy/transform (outside Geometry) | 0.736 | 0.756 | 0.718 |
| Segment preparation | 0.397 | 0.402 | 0.388 |
| Arc-length prefix + bounds hierarchy | **150.634** | **150.394** | **150.154** |
| First projection | 6.724 | 6.958 | 7.077 |
| Post-migration projection | 5.668 | 5.834 | 5.905 |
| Geometry parent | 162.954 | 163.754 | 163.674 |

The hierarchy phase averages 8.226 ms per step; the two projections average
0.378 and 0.317 ms per step. Both projection phases include any view resizing.
The parent contains segment/hierarchy construction and both projections; the
post-migration projection is also inside Migration. Path copy/transform is
outside Geometry. Differences of rank maxima need not add exactly: the mean
Geometry residual is approximately -0.052 s/turn (range -0.469 to +0.165).

The [figure](evidence/analysis/results/geometry-profile/geometry-profile.pdf),
[phase CSV](evidence/analysis/results/geometry-profile/geometry-phases.csv),
[case CSV](evidence/analysis/results/geometry-profile/profile-cases.csv),
[complete native timers](evidence/analysis/results/geometry-profile/all-timers.csv)
and [machine-readable report](evidence/analysis/results/geometry-profile/profile-summary.json)
accompany the measurements.

## Interpretation and next target

`buildPathHierarchy()` launches `Kokkos::TeamPolicy<>(1, Kokkos::AUTO)`: one GPU
team for the entire stage. The arc-length prefix is computed serially inside
`Kokkos::single(PerTeam)`, followed by all bounds-tree levels using that team's
threads. The measured timer covers both operations; it does not establish their
individual contributions. This identifies prefix/hierarchy construction as the
next optimisation target. Candidate approaches are reusing the hierarchy in a
fixed reference frame, or parallelising its construction. Those changes would
need separate numerical/MPI validation and are not part of this task.

These measurements add completed-device timing boundaries. The Geometry parent
is about 163.5 s/turn here, compared with about 148.9 s/turn in the previous
identical smoke inputs. The extra synchronization and independent run variation
mean the instrumented parent should not replace the uninstrumented baseline.
MainTimer changed by +0.80%, +1.80% and -1.56% for 50/70/90 respectively; these
single measurements do not isolate instrumentation overhead. Smoke statistics
and step logging occur every step, whereas production uses a cadence of 1000.
No production-speed claim follows from this profile.

## Physics, tests and provenance

All three RF smoke gates passed with unchanged tolerances: both 60 kV gaps,
retention of all 131072 particles, finite output, and longitudinal phase space.
At the common station on turn one, rms bunch lengths remain 1.49908–1.49914 m
and rms kinetic-energy spreads 0.600079–0.600084 MeV. Fitted gap voltages span
59.333–60.229 kV. The original frozen input/data checksums match all 22 files.

Each case used 22854 steps at 20 ps, the same 128 x 128 x 763 full-ring mesh,
two MPI ranks/two GPUs, seven CPUs per rank, OMP_NUM_THREADS=1, batch size 128,
the same MPICH settings, KV distribution, RF and 0.6 MeV rms energy spread.
The full-ring longitudinal grid provides approximately 128 cells across the
bunch. The inputs retain MAX_Y_POWER=5.

Local OpenMP and LUMI HIP builds passed the five-launch matrix: Algorithm and
Numerics on one rank; Parallel on 1, 2 and 4 ranks. The existing MPI-only
Numerics configuration check is skipped on one rank. The distributed exact-field
and migration oracle now also verifies one sample per solve for each new phase,
including empty ranks, and zero post-migration samples on a single rank.
There are no numerical tolerance changes. The source diff passed review and
`git diff --check`. Existing user edits were retained; no commit or push was made.

Only four tracked files changed relative to the prior baseline: Algorithm.cpp,
Poisson.h, the existing distributed test, and its README. The instrumentation-only
patch is in `instrumentation-only.patch`. The added local Kokkos fences affect
synchronization, while kernel arithmetic and MPI operation order remain intact.

- GPU build/tests: **24137889**.
- Short profiles: **24138014 / 24138015 / 24138016** for 50/70/90.
- RF validation and geometry analysis: **24138017**.
- GPU executable SHA256: `afafed3471a936b09ca77c267283c766217e1601b761d885a7ca2da60bd66052`.
- Source fingerprint: `8d178f03d8602bb28a2fedb71dc1291464146d5f963658508ee2d50bc1848728`.

LUMI root:

```text
/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/geometry-89288ced6-20261129
```

Native files are under `emittance-E/outputs/smok-JOB/timing.dat`; results are
under `analysis/results/geometry-profile`. The previous master baseline was
preserved. All 61 collected evidence files and 16 producer result files passed
SHA256 checks, and the previous smoke reference JSON matches its earlier local
copy. The breakdown figure was visually inspected.

## Reproduce the analysis

On a LUMI compute allocation, in the root above:

```bash
module load cray-python/3.11.7
export PYTHONPATH="$PWD/analysis:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR=/tmp/prab-geometry-mpl
sha256sum --check workflow.sha256
python validate_outputs.py smok 24138014 24138015 24138016
python analyse_profile.py 24138014 24138015 24138016
```

`analysis.sbatch` records the full batch environment. Tracking uses `run.sbatch`
and direct `srun`; timing comes only from native timing.dat. No timing wrapper
or timing.json was introduced. `prepare_workflow.py`, `stage_remote.py` and
`submit_profiles.py` retain the build/staging/submission procedure. The latter
submits only the three authorised smoke cases and their analysis.
