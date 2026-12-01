# Ten-turn NAFF and one/two-GPU scaling comparison

All three two-GPU NAFF analyses pass. Maximum core tune-depression change versus the same-build one-GPU reference is **2.161e-08**. Two GPUs take **15.7–16.7% longer**, despite the cumulative per-rank forward/inverse FFT timers approximately halving. The additional distributed halo/migration work, synchronization and instantaneous slab imbalance explain why extra GPUs do not provide a speedup for this configuration.

## Tune shifts

| ε (π mm mrad) | Zhou ΔQx | 1 GPU ΔQx | 2 GPUs ΔQx | Zhou ΔQy (approx.) | 1 GPU ΔQy | 2 GPUs ΔQy |
| --- | --- | --- | --- | --- | --- | --- |
| 50 | -0.491300 | -0.521992 | -0.521992 | -0.533332 | -0.549662 | -0.549662 |
| 70 | -0.350500 | -0.389521 | -0.389521 | -0.383954 | -0.391268 | -0.391268 |
| 90 | -0.263600 | -0.325951 | -0.325951 | -0.300967 | -0.342211 | -0.342211 |

Maximum depression is `min(accepted Q) − Q0` within `|initial s| < 0.15 m`, with Q0=(3.2331550674403444,2.813216350386136). These are KV OPALX results. Zhou horizontal values are the existing PIC core comparison using paper Qx0=3.233; vertical values are an approximate digitized visible hull using paper Qy0=2.813, not an explicitly reported numerical maximum. The previously observed difference from Zhou persists; MPI count does not explain it.

## Reproducible NAFF and identity checks

Use the identical frozen DBA nafflib 2.1.1 estimator, Hann order 2, normalized complex signals and arithmetic mean removal, signed Q=−8f, unchanged coherence/phase/edge cuts. Fit every available 79–81 ordered station record from ten nominal reference turns; skip zero records, no padding or truncation. Frozen helper/library hashes match the one-GPU analysis, and synthetic-frequency plus serial/worker checks pass.

Two-rank native IDs follow `2*(source_row % 65536) + source_row//65536`; one-rank native ID equals source_row. Pair all 131072 particles by source_row, independently checking input labels and final six-dimensional states. Never compare equal native IDs across these MPI layouts.

Largest common-particle tune difference at the 95th percentile: 5.226e-09; largest individual difference: 1.660e-06. Acceptance changes summed across cases/planes: gained 0, lost 0; changed record-count entries summed across cases/planes: 0. Per-plane counts and source-row comparisons are in `paired-tune-differences.csv`.

Every case retains all131072 particles, finite final states and the requested final time, with183 finite statistics records. Largest relative final spread change: 1.463e-09; largest matched-particle RMS/one-GPU spread: 7.278e-07. Both RF gaps and the existing turn9 longitudinal gates pass without changing tolerances.

| emittance | sigma_s_m | sigma_E_MeV | gap0_kV | gap1_kV |
| --- | --- | --- | --- | --- |
| 50 | 1.494303 | 0.602195 | 59.949554 | 59.947779 |
| 70 | 1.494950 | 0.601949 | 60.013557 | 59.910633 |
| 90 | 1.495314 | 0.601811 | 60.044044 | 59.985243 |

## Runtime and interpretation

| ε | 1 GPU s/turn | 2 GPUs s/turn | Runtime increase % | Parallel efficiency |
| --- | --- | --- | --- | --- |
| 50 | 309.199928 | 360.799916 | 16.688228 | 0.428492 |
| 70 | 311.199927 | 360.299916 | 15.777635 | 0.431862 |
| 90 | 311.499927 | 360.499916 | 15.730337 | 0.432039 |

Times come from timing.dat mainTimer wall maximum divided by the identical nominal turn count; startup and diagnostics are included. Same Release -O3 gfx90a executable, inputs,131072 particles,20ps,128×128×763 full-ring grid, batch128, two60kV gaps and0.6MeV rms spread. These runs precede the later Enge workspace change. OneGPU and twoGPU runs were separate allocations, so node variation is not measured by repeats.

![GPU scaling](analysis/results/two-gpu-scaling/two-gpu-scaling.png)

| Native timer | 1 GPU s/turn | 2 GPUs s/turn | Change s/turn |
| --- | --- | --- | --- |
| 2D5 E Halo | 0.000000 | 45.639989 | 45.639989 |
| 2D5 FFT Back | 13.169997 | 6.668998 | -6.500998 |
| 2D5 FFT Rho | 12.829997 | 6.544998 | -6.284999 |
| 2D5 Migration | 0.000000 | 24.179994 | 24.179994 |
| 2D5 Rho Halo | 0.000000 | 24.489994 | 24.489994 |
| 2D5 Solve | 94.799978 | 152.999964 | 58.199986 |
| External field eval | 136.399968 | 72.219983 | -64.179985 |
| TIntegration2 | 1.916000 | 59.329986 | 57.413987 |
| mainTimer | 309.199928 | 360.799916 | 51.599988 |

The full native table is `timer-comparison.csv`. These are cumulative per-rank maxima of overlapping/nested timer regions, not a disjoint global critical-path partition. In particular, do not add `2D5 Solve` to its halo/FFT/migration children, nor mistake the increase in `TIntegration2` for slower Boris arithmetic.

Reported rank0 call counts and means for the50 case:

| Build | Reported rank | Timer | Calls | Mean µs/call |
| --- | --- | --- | --- | --- |
| gpu1 | 0 | 2D5 FFT Rho | 365650 | 350.970000 |
| gpu1 | 0 | 2D5 FFT Back | 365650 | 360.234000 |
| gpu2 | 0 | 2D5 FFT Rho | 183654 | 356.398000 |
| gpu2 | 0 | 2D5 FFT Back | 183654 | 363.109000 |

The reported forward FFT mean is about351µs with oneGPU and356µs with two; inverse FFT means are about360 and363µs. The cumulative rank timer halves mainly because the rank performs half the launches, not because individual FFTs become2×faster. These means span full and tail batch sizes; they are native host timer statistics, not hardware-counter kernel latency.

## Why two GPUs are slower

1. **Distributed overhead at every step.** The frozen FFT2D5 path migrates particles to longitudinal slabs, recomputes their projection after migration, accumulates charge halos, and fills field halos. Charge/field halo stages include allocation/packing, MPI, waiting/unpacking and transverse guard clearing. The timer does not separate these costs. The cumulative per-rank FFT timers fall by about2×, but this alone does not measure their global critical path; the inclusive solver timer grows from94.8 to153.0s/turn in the50 case.

2. **GPU IPC is explicitly disabled.** Both launch scripts set MPICH_GPU_SUPPORT_ENABLED=1 and MPICH_GPU_IPC_ENABLED=0. Frozen IPPL halo code allocates its MPI archive in the field view memory space and passes its buffer to MPI; this HIP build uses GPU-attached buffers. HPE documents that disabling GPU IPC uses a two-copy shared-memory path involving device/host copies. This is a documented contributor, but these captures cannot assign an exact fraction of halo time to staging. [HPE Cray MPI 25.03 documentation](https://cpe.ext.hpe.com/docs/25.03/mpt/mpich/intro_mpi.html).

3. **Two barriers inside the second integration step.** Frozen ParallelTracker::kickParticles and pushParticles each call a Kokkos fence and MPI barrier. TIntegration2 therefore includes waiting for the other rank and preceding work, not just kick/drift kernels. It rises from1.916 to59.33s/turn in the50 case. Asynchronous external-field attribution and different local particle work can move waiting between timer regions.

4. **Full-ring slabs split a localized moving bunch poorly.** The solver grid covers fixed s∈[0,L] and migration follows slab ownership. A station0/4 crossing-time reconstruction for ideal half-ring slabs estimates ≥95% of the particles on one side for≈86.2% of time, despite the time-average load being50/50. This supports severe instantaneous imbalance; it is not measured per-rank particle-count history or hardware wave occupancy. It neglects the actual odd763-slice boundary and closest-path projection offset. The first nominal turn is excluded only from this load estimate; all turns remain in NAFF.

| emittance | minimum_side0_fraction | maximum_side0_fraction | fraction_time_at_least95percent_on_one_side | fraction_time_at_least99percent_on_one_side | mean_side0_fraction |
| --- | --- | --- | --- | --- | --- |
| 50 | 0.000000 | 1.000000 | 0.862389 | 0.805376 | 0.499996 |
| 70 | 0.000000 | 1.000000 | 0.862328 | 0.805352 | 0.499996 |
| 90 | 0.000000 | 1.000000 | 0.862334 | 0.805327 | 0.499997 |

## Next optimisation experiment

First verify per-rank GPU visibility/device selection and test a correct GPU-IPC-enabled launch against this control, with unchanged inputs and beam gates. LUMI documents that Slurm cgroup binding can hide peer GPUs and require the current fallback; merely changing the environment variable is insufficient. [LUMI GPU-aware MPI guidance](https://lumi-supercomputer.github.io/LUMI-training-materials/2day-20241210/02-CPE/). Then measure per-rank particle/occupied-slice counts and separate halo allocation, packing, MPI wait and unpacking. Evaluate removal of redundant pusher barriers only after auditing dependencies and testing MPI1/2/4. A bunch-balanced/occupied-slice distribution is a longer-term option. No launch flags, C++ code or tracking runs were changed in this analysis.

## Artifacts and reproduction

LUMI root: /flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn10-gpu2-044cef873-20261130. NAFF results: `analysis/results/two-gpu-naff`; scaling evidence: `analysis/results/two-gpu-scaling`. Analysis job24168283 completed successfully in about3minutes. `jobs.json`, SHA receipts, producer code, helper/library hashes and large-file hash references preserve provenance. Compact evidence is local; large fits, paired tables and raw H5 remain on LUMI.

```sh
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-two-gpu-naff-20261130/reduce_scaling.py
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-two-gpu-naff-20261130/write_report.py
```

To recompute the fits on LUMI, verify `two-gpu-naff-workflow.sha256` and submit `two-gpu-naff.sbatch` from the campaign root into a fresh output directory; the existing completed results are authoritative. The stage/submit script is idempotent and does not submit a duplicate job.

## Footprints

### 50 π mm mrad

![Two-GPU footprint 50](analysis/results/two-gpu-naff/two-gpu-footprint-50.png)

### 70 π mm mrad

![Two-GPU footprint 70](analysis/results/two-gpu-naff/two-gpu-footprint-70.png)

### 90 π mm mrad

![Two-GPU footprint 90](analysis/results/two-gpu-naff/two-gpu-footprint-90.png)

