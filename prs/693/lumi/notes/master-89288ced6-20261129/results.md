# Completed merged-master PRAB RF baseline

All stages passed: GPU build, 13 test launches on 1/2/4 MPI ranks, three RF
smokes, three ten-turn production cases, and the full-record DBA NAFF analysis.
One MPI-only configuration test was intentionally skipped on a single rank.
The source/test diff passed `git diff --check` and was reviewed. No commit or
push was made. The only additional C++ edit during validation corrected a
multi-rank test's expected global particle count; numerical tolerances were
unchanged.

LUMI root:
`/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/master-89288ced6-20261129`

| Stage | 50 | 70 | 90 |
|---|---:|---:|---:|
| Smoke | 24122468 | 24122469 | 24122470 |
| Production | 24122797 | 24122798 | 24122799 |

Successful GPU build/tests: 24122445. Production validation and NAFF: 24122800.
The first compilation succeeded, but an executable-path assumption prevented
test launching; correcting discovery and resuming the build resolved this.
No tracking case used that failed attempt.

## Results and evidence

The final table is in
`analysis/results/naff-comparison/COMPARISON.md`; its CSV,
full-precision JSON, native timings, three comparison figures, longitudinal
checks and provenance accompany it. Full particle and paired-tune CSVs and
trajectories remain in the corresponding LUMI result directory.

The two builds agree in the maximum core tune depressions within 2.18e-8.
Acceptance sets and per-particle record counts are unchanged. Across all
commonly accepted particles, the largest individual tune difference is
8.02e-6; the largest 95th-percentile absolute difference is 1.04e-8.
Runtime changes are -1.17%, +0.42% and 0.00% for 50, 70 and 90 respectively.
These single runs establish essentially unchanged runtime, without evidence
of a material speed improvement.

All cases retained all 131072 particles. At the last common reference station
(turn 9), rms bunch lengths are 1.4943–1.4953 m and rms energy spreads are
0.60181–0.60219 MeV; both RF gap fits remain near 60 kV.

This compares the combined merged OPALX/IPPL source and preserved count-exchange
changes with the previous RF executable, rather than isolating any one change.
OPALX base HEAD: `89288ced694b96d0f50e71c69469f49ae57264e3`.
IPPL base HEAD: `78651d0ba01a831333bf515cf37c2349a2511135`.
The exact dirty-source fingerprint and executable SHA are recorded in the
request and provenance files. The old build and old results were preserved.

## Frozen benchmark and analysis

The 22 physics input/data files match the previous RF productions byte for byte.
They use a KV transverse beam, 300 MeV, 131072 macroparticles, 2.08e13 protons,
Gaussian rms bunch length 1.5 m, rms kinetic-energy spread 0.6 MeV, and two
60 kV RF gaps. `MAX_Y_POWER=5` in these frozen RF inputs. FFT2D5 uses ORIGINAL,
no pipe and no longitudinal space-charge field. The full-ring mesh is
128 x 128 x 763, giving approximately 128 longitudinal cells across the bunch.
The step is 20 ps; production has 182825 steps (ten reference turns).
Each tracking job uses two MPI ranks and two GPUs, seven CPUs per rank,
OMP_NUM_THREADS=1 and 2D5BatchSize=128. It launches OPALX directly with `srun`.

Runtime is native `timing.dat` mainTimer wall maximum divided by nominal turns,
including startup and diagnostics. Nested solver timers are not added to it.
There is no timing wrapper or timing.json dependency.

The same nafflib 2.1.1 implementation as the DBA analysis fits all available
79–81 records from eight stations across the full ten-turn run. It uses the
previous RF analysis's normalized complex signals, mean subtraction, Hann
window of order 2, sign convention Q=-8f, and unchanged coherence/phase/edge
cuts. No initial turns are discarded and no padding is applied. Maximum tune
depression means minimum accepted Q minus the common bare reference, in the
initial bunch core |s|<0.15 m. It is not the median or a maximum over all
longitudinal slices. Bare reference: (3.2331550674403444, 2.813216350386136).
Zhou's horizontal PIC values and approximate digitized Fig. 6 hull are carried
forward from the verified previous report; no new paper digitization was done.

## Reproduce the postprocessing

Run the following on a LUMI compute allocation (the production trajectories
must remain at the paths in `pipeline-state.json`):

```bash
cd /flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/master-89288ced6-20261129
module load cray-python/3.11.7
export PYTHONPATH="$PWD/postprocess-helpers:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-dba-deps:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps:$PWD/analysis"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
sha256sum -c pipeline.sha256
python analyze_baseline_naff.py
```

`pipeline.sbatch` also records the complete batch environment and temporary
cache setup. Do not resubmit tracking merely to repeat the postprocessing.
`collect_evidence.py ROOT ARCHIVE` collects the small final evidence without
the bulk trajectories or particle-tune CSVs.

The downloaded archive SHA256 is
`5800999a7720fc8c72aefde91ba32b67bfe7cb09c56f9fd1da14f38c6c734c89`.
All 55 extracted evidence files and all 37 selected analysis files were checked
against their SHA256 manifests. The three footprint figures and smoke phase
space/gap figures were visually inspected.
