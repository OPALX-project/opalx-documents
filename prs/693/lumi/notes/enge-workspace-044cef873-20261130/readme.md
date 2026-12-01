# General Enge edge workspace experiment

Workspace reuse reduced median unprofiled 512-step process time by **7.42%**, with Enge private scratch decreasing from **768 to 448 bytes/thread**. The same-GPU counter samples show lower Enge duration and memory traffic without increasing VGPR usage. All relevant local/HIP tests and structural beam checks pass. This is a short-run result; full-turn speedup remains unmeasured.

The experiment changes only symmetric Enge point evaluation: retain the first edge derivative prefix and reuse one recurrence workspace for the second edge. Declared automatic storage changes from 640 to 424 bytes per point. Coefficients, requested orders 0–12, recurrence arithmetic, edge-combination order, mesh, RF, step, particle input and launch geometry are unchanged. Source/binary hashes and exact commands are in the evidence.

![Workspace comparison](workspace-comparison.png)

## Controlled measurements

Baseline and candidate run consecutively on the same allocated GPU: baseline, candidate, candidate, baseline; each uses the same 512-step deck and 131072 particles. Extra OPALX profiling timers are off. Median process time changes **-7.42%**, from **17.5297 to 16.2285 s**. Two repetitions per executable and short records do not establish production uncertainty or runtime per complete turn.

| Build | Kernel | VGPR/thread | Private B/thread | Occupancy % | Traffic MiB/dispatch | Duration µs |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | Candidate scan | 116 | 0 | 33.1408 | 3.0214 | 1124.6490 |
| baseline | Enge | 64 | 768 | 16.2617 | 82.1843 | 152.3210 |
| baseline | FFA coordinates | 96 | 0 | 24.2447 | 10.2146 | 24.1605 |
| baseline | FFA field | 92 | 0 | 31.7149 | 25.6905 | 54.4010 |
| baseline | FFA phi | 8 | 0 | 30.9228 | 5.0082 | 11.2000 |
| baseline | Frame rotation | 16 | 0 | 26.9896 | 3.1448 | 10.2400 |
| baseline | Frame translation | 16 | 0 | 27.4866 | 3.1578 | 10.0800 |
| candidate | Candidate scan | 116 | 0 | 33.1949 | 3.0214 | 1122.4095 |
| candidate | Enge | 64 | 448 | 34.7688 | 75.9966 | 121.6010 |
| candidate | FFA coordinates | 96 | 0 | 24.0837 | 10.1844 | 23.0400 |
| candidate | FFA field | 92 | 0 | 32.3645 | 25.7092 | 54.9605 |
| candidate | FFA phi | 8 | 0 | 30.3360 | 5.0038 | 10.8000 |
| candidate | Frame rotation | 16 | 0 | 27.7514 | 3.1520 | 10.6405 |
| candidate | Frame translation | 16 | 0 | 27.1927 | 3.1700 | 10.3200 |

The baseline above is a new same-GPU repeat; its Enge occupancy differs from the earlier allocation, so use these paired values for this comparison.

The paired counter replays use the same 128-step deck and select dispatches 5–10 per compiled kernel, matching the earlier capture. These dispatches can precede tracking warmup. Durations are instrumented replay durations, not clean kernel latency. Private scratch can contain local arrays and/or spills; these captures do not distinguish them. SDK video-memory traffic includes cache/interface effects.

## Native timing

Native `mainTimer` medians are 17.005 → 15.685 s (7.76% less). The legacy `External field eval` timer changes from 4.0935 → 2.9110 s (28.89% less). These timers overlap with child work; asynchronous execution can shift attribution across component boundaries. The total process/native main timer and paired hardware captures supply the main performance evidence.

Selected unprofiled native timers (seconds; median/min/max across two runs):

| which | timer | count | min | median | max |
| --- | --- | --- | --- | --- | --- |
| baseline | 2D5 Solve | 2 | 2.9010 | 2.9050 | 2.9090 |
| baseline | 2D5 Warmup | 2 | 6.0670 | 6.0915 | 6.1160 |
| baseline | External field eval | 2 | 4.0680 | 4.0935 | 4.1190 |
| baseline | mainTimer | 2 | 16.8900 | 17.0050 | 17.1200 |
| candidate | 2D5 Solve | 2 | 2.7940 | 2.8010 | 2.8080 |
| candidate | 2D5 Warmup | 2 | 6.0920 | 6.0920 | 6.0920 |
| candidate | External field eval | 2 | 2.8830 | 2.9110 | 2.9390 |
| candidate | mainTimer | 2 | 15.6800 | 15.6850 | 15.6900 |

The complete timer table is in `evidence/analysis/native-timing-summary.csv`.

The candidate trace is reduced after the same 100-step warmup as the preceding baseline trace. `trace-comparison.csv` contains per-kernel comparisons, but the historical trace came from another allocation; use the same-GPU clean runs for performance conclusions. Tracing changes scheduling and adds overhead.

## Correctness

All 512-step and 128-step states retain every particle ID, contain finite coordinates and momenta, and finish at the matched physical time. The available SDDS statistics record has 49 matching columns and one sample per capture, with finite values and matching times. This is not a time-history check. Maximum relative final spread difference across the paired captures: **7.638e-13**. Maximum matched-particle RMS difference normalized by beam spread: **2.117e-10**. See the matched-particle and available-statistics comparison CSVs. No numerical tolerance changed. Short captures do not validate new full-turn RF/tune behavior.

Local OpenMP and LUMI HIP tests each contain 13 MPI launches: Enge, asymmetric Enge, full ScalingFFA and FFT2D5 on 1/2/4 ranks, plus single-rank device integration. Enge's independent references cover arbitrary coefficients through degree 13, every requested prefix 0–12, scales, tails and guarded outputs. HIP multi-rank tests allocate distinct GPUs.

## Reproduction

Campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-workspace-044cef873-20261130`. Build and profile jobs: `24159203`, `24159204`. Release -O3 -DNDEBUG, HIP gfx90a. Source fingerprint `38fece9faf9df05c9574e91ee935d3f4087bf5151fa7f672d3826a67922192e9`. Profiling workload **129.51 s**; compilation/tests are separate.

Local commands:

```sh
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-enge-workspace-20261130/run_local_tests.py
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-enge-workspace-20261130/make_report.py
```

Remote reduction uses the existing CrayPython 3.11.7 module and `PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps`, followed by `python analyse_remote.py` in the campaign directory. Raw H5/stat/trace files stay beside their captures. Compact evidence, producer hashes and build test logs are in `comparison-evidence.tar.gz`; `collection-receipt.json` records its verified SHA256.
