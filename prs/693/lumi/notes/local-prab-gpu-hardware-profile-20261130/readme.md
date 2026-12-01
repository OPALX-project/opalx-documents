# PRAB GPU hardware profile

ROCm tracing, hardware counters and owned-GPU memory sampling are working on the existing Release (-O3 -DNDEBUG), gfx90a executable. No OPALX implementation or numerical tolerance changed. The 50 pi mm mrad case retains 131072 macroparticles in every replay.

Total application/profile workload across the initial capture and two focused follow-ups: **171.2 s** (about 2 min 51 s). Jobs: trace/counters **24158121**, memory sampling **24158222**, occupancy/byte metrics **24158269**; all completed 0:0.

![GPU hardware overview](gpu-hardware-overview.png)

## Main findings

- Clean replay, at the stable peak-memory plateau: sampled GPU busy **95–99%** over 9 approximately one-second samples. This measures GPU activity, not wave occupancy.
- Observed VRAM peak **1.655 GiB** out of **63.984 GiB** (2.59%). Global memory capacity has substantial headroom.
- Enge: **64 VGPR/thread, 768 bytes private scratch/thread, 13.6% achieved occupancy**. Private scratch can hold addressable arrays and/or spilled registers; these measurements do not distinguish the two.
- FFA coordinates/field: **96/92 VGPR/thread**, no private scratch, **24.4/31.7%** occupancy. Candidate selection uses **116 VGPR/thread**, with **32.9%** occupancy. Register count alone therefore does not explain all occupancy differences.
- All sampled kernels launch **1024 threads per workgroup**. That large launch shape is worth testing alongside workspace changes; this profile does not establish a better block size.
- Enge reads approximately **25.60 MiB** and writes **57.57 MiB** per sampled dispatch. These are SDK FetchSize/WriteSize metrics, which include cache/memory effects, rather than software payload sizes.

## Kernel resource measurements

| Kernel | VGPR/thread | SGPR/wave | Private scratch B/thread | Occupancy % | Read MiB/dispatch | Write MiB/dispatch |
|---|---:|---:|---:|---:|---:|---:|
| Enge derivatives | 64 | 80 | 768 | 13.63 | 25.598 | 57.569 |
| FFA coordinates | 96 | 48 | 0 | 24.41 | 3.003 | 7.257 |
| FFA field | 92 | 112 | 0 | 31.71 | 18.000 | 7.991 |
| Candidate scan | 116 | 112 | 0 | 32.88 | 3.021 | 0.000 |
| Frame rotation | 16 | 32 | 0 | 25.68 | 3.000 | 0.145 |
| Frame translation | 16 | 48 | 0 | 26.03 | 3.001 | 0.156 |
| Spiral-angle copy | 8 | 16 | 0 | 29.47 | 5.000 | 0.002 |

Occupancy is the installed ROCm SDK OccupancyPercent derived metric. Values are medians of six selected dispatches per kernel. They are not percentages of wall time and should not be interpreted as the GPU being idle for the remaining percentage.

## Timing interpretation

The instrumented trace contains a 9.021 s window after 100 warmup steps, with 165948 kernel dispatches. Unioned kernel execution occupies 5.154 s (57.13%). This trace enabled HIP API, Kokkos/ROCtx markers, kernel/copy and scratch tracing. Its 28.32 s application wall time versus 18.95 s clean wall time demonstrates material instrumentation overhead. The 57.1% fraction describes that traced execution, not production utilization. Clean SMI measurements show 95–99% busy during the stable allocation plateau.

The GPU-time categories are a disjoint classification of kernel names; they are not the native end-to-end wall-time distribution. Native startup, host traversal, synchronization and diagnostic I/O must be considered separately. SDK memory request counts can include cache and interface effects; these samples do not prove DRAM bandwidth saturation.

## What to optimize next

1. Reduce the general Enge workspace lifetime/footprint. Reuse one edge workspace and retain only the first edge derivative prefix; consider order-sized implementations for every supported derivative order, retaining arbitrary coefficients and the generic path. Measure both scratch traffic and resulting register usage.
2. Test general GPU workgroup choices, such as 128/256 against 1024, for fringe and field kernels. Smaller blocks are an experiment, not a guaranteed occupancy or runtime improvement.
3. Then evaluate coordinate/fringe/field fusion and frame-aware contribution accumulation. The current resource measurements argue for checking register/private-memory growth before a large fused kernel. A change from View to mdspan by itself does not alter execution or guarantee register allocation.

No field-map-specific coefficients, cutoffs, interpolation tables or reduced expansion orders are proposed. Implementations still require arbitrary-coefficient/order tests on 1/2/4 MPI ranks, paired profiling-off timing, and beam/RF/tune regression checks.

## Validation and limitations

All matched 512-step replays finish at the identical physical time and retain all 131072 IDs with finite coordinates/momenta. Maximum relative final spread difference: **3.157e-13**; maximum matched-particle RMS difference normalized by beam spread: **1.957e-10**. The 128-step occupancy replay separately passes retention, finite-state and time checks. These short runs do not provide a complete revolution or new tune/RF validation; the preceding full-ten-turn campaign supplies that validation.

The first telemetry helper used time.time_ns, unavailable in the native Python 3.6 environment. Only that sampler was corrected and replayed; all first-job tracing/counter captures succeeded. v1/v2 helpers and logs are preserved. Counter-only SDK output retains compiled C++ names, so analysis maps the verified evaluator lambda order and source function names to their Kokkos labels; original names are retained in counter-samples.csv.

The GPU agent reports 110 CUs, 32 maximum waves/CU, and product AMD Instinct MI250X. Memory sampling selects only HIP device 0 by its verified PCI bus ID, then the matching SMI card. The small sampler context is included in reported VRAM; one-second sampling can miss shorter peaks.

## Reproduction and data

Campaign:

```text
/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130
```

Raw trace/counter CSVs remain under emittance-50/outputs/*/hardware/. Compact analysis CSVs, GPU telemetry, metric definitions and hash references are in analysis/. The initial script, corrected sampler and occupancy replay remain at campaign root. Native profiling timers were disabled for all captures. Sources/binary/input digests are recorded in request.json and evidence manifests.

Verified compact evidence archive SHA256: `44a2653ca9f0aa6715d0b4bade5fa5eecc067886505c8994fb684ed274dad85d`.

Reproduce the reduction on LUMI with its existing CrayPython 3.11.7 and naff-python311-deps environment:

```sh
python analyse_remote.py
```

Regenerate this local report/figures:

```sh
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-gpu-hardware-profile-20261130/make_report.py
```

Counter field semantics and metric definitions: [ROCm SDK 0.5 tracing/counters](https://rocm.docs.amd.com/projects/rocprofiler-sdk/en/docs-6.3.3/how-to/using-rocprofv3.html); installed definitions are preserved in evidence/analysis/metric-definitions.txt.
