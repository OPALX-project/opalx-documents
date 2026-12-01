# Short two-GPU IPC and visibility comparison

All three launch/beam checks pass. **There is no clear application speedup in this short trial.** Shared-visibility IPC on changes native mainTimer by **+0.197%** versus shared-visibility IPC off, and **-0.473%** versus the original launch. The isolated GPU-buffer MPI exchange improves strongly, so correct visibility and functioning IPC do not by themselves establish a lattice runtime gain.

| Launch | mainTimer_s | MPI_GB_s |
| --- | --- | --- |
| Original, IPC off | 97.190000 | 2.923670 |
| Shared, IPC off | 96.540000 | 2.875610 |
| Shared, IPC on | 96.730000 | 40.933900 |

![Native timing and transfer comparison](analysis/results/ipc-timing-comparison.png)

## Controlled setup

Same physical GPUs PCI0000:c6:00.0 and0000:de:00.0 on nid005087, two MPI ranks, same7CPU/rank request,131072 particles, Release-O3 HIPgfx90a executable SHA `127a5171566a519dffd6addbdcd6999e911d981b2a5f7e05967a299234568569`. Binary/source fingerprint matches the existing two-GPU ten-turn baseline, before the later Enge workspace change. Same lattice, particles,20ps step,128×128×763 full-ring grid,batch128,MAX_Y_POWER5,two60kV gaps and0.6MeV initial rms spread. Only requested duration is shortened from182825 to4096 steps, or0.224039 nominal turn. All three decks/metadata are identical to each other. Native extra profiling timers are off; Kokkos prints its device configuration once at startup in all variants.

- Original: `--gpus-per-task=1 --gpu-bind=map_gpu:0,1 --gres-flags=allow-task-sharing`, IPC off. Each rank sees one selected GPU, numbered0 in its runtime.
- Shared visibility, IPC off: omit per-task GPU restriction, use `--gpus-per-node=2 --gpu-bind=none --gres-flags=allow-task-sharing`; both ranks see the same two job GPUs. Set `KOKKOS_DEVICE_ID=$SLURM_LOCALID`, and clear HIP/CUDA visibility overrides while preserving Slurm's job-scoped ROCR_VISIBLE_DEVICES=0,1.
- Shared visibility, IPC on: identical shared launch, changing only `MPICH_GPU_IPC_ENABLED=0` to1. `MPICH_GPU_SUPPORT_ENABLED=1` in all modes. Other MPI settings and CPU binding remain fixed.

Preflight confirms the same distinct physical device pair in every mode. In shared mode rank0 selects logical0 and rank1 selects logical1; the actual OPALX Kokkos configuration independently prints these selections. The IPC-on preflight successfully exports/imports HIP IPC memory handles, verifies a peer device copy, and verifies MPI_Sendrecv of GPU buffers. Transfer timing uses64 bidirectional2MiB exchanges after4 warmups; reported GB/s is per direction using maximum elapsed time across ranks, not summed bidirectional bandwidth. This verifies capability/configuration, not the transport trace for each production MPI message.

The shared approach follows [LUMI's binding guidance](https://lumi-supercomputer.github.io/LUMI-training-materials/2day-20260422/202-Binding/). The original mapping was not shown to be incorrect: current LUMI guidance also supports custom GPU binding with allow-task-sharing. The explicit shared-visibility control separates binding changes from IPC changes.

## Native component costs

Seconds for the same4096 steps; percentages compare shared IPC on against shared IPC off:

| timer | original-ipc0 | shared-ipc0 | shared-ipc1 | IPC_change_percent |
| --- | --- | --- | --- | --- |
| 2D5 Solve | 42.540000 | 42.350000 | 42.580000 | 0.543093 |
| 2D5 Rho Halo | 5.293000 | 5.297000 | 6.189000 | 16.839721 |
| 2D5 E Halo | 13.470000 | 13.440000 | 12.580000 | -6.398810 |
| 2D5 Migration | 14.620000 | 14.540000 | 14.910000 | 2.544704 |
| TIntegration2 | 26.120000 | 25.640000 | 25.810000 | 0.663027 |

Field halo time falls by about6.4%, while charge halo time rises by about16.8%; the inclusive solver and total runtime remain essentially unchanged. These are single captures, so those individual changes are observations rather than statistically established causal effects. Native timer regions overlap and rank maxima need not occur on the same rank; do not add the inclusive solver to its children or infer an exact global critical-path partition.

The faster standalone MPI exchange does not prove OPALX is using the same fast transport for every message. Packing/unpacking, allocation/resize, transverse guard clearing, synchronization and registration/cache behaviour are not separated by these timers. The frozen IPPL MPI archive already uses raw hipMalloc buffers rounded to64KiB; it should not be confused with generic Kokkos hipMallocAsync allocations. No allocator change was made. Source evidence is preserved in `source-audit/` with checksums.

Next measurements should split halo packing, MPI wait/transfer, unpacking and allocation/resize, and time the existing pusher barriers. Fixed full-ring slab imbalance remains a separate limitation from the preceding scaling investigation. This experiment does not support GPU-IPC configuration alone as the dominant end-to-end fix.

## Beam diagnostics

Every variant retains all131072 exact particle IDs, finite six-dimensional final states, the identical final time8.192e-8s, and5 finite49-column SDDS records with matching sample times and no particle loss. Maximum relative final spread change is **1.304e-12**; maximum matched-particle RMS difference divided by baseline spread is **8.658e-10**. Comparisons use the same two-rank IDs and identical input-row assignment. All existing applicable longitudinal/phase range checks pass without changing tolerances.

| variant | particles | sigma_s_m | sigma_E_MeV | first_gap_particles | first_gap_phase_mean_rad | first_gap_phase_sigma_rad |
| --- | --- | --- | --- | --- | --- | --- |
| original-ipc0 | 131072 | 1.499222 | 0.600015 | 131016 | 0.000202 | 0.131362 |
| shared-ipc0 | 131072 | 1.499222 | 0.600015 | 131016 | 0.000202 | 0.131362 |
| shared-ipc1 | 131072 | 1.499222 | 0.600015 | 131016 | 0.000202 | 0.131362 |

![Longitudinal comparison](analysis/results/ipc-longitudinal-comparison.png)

The longitudinal histogram uses every particle's first station1 crossing at45degrees, with s=−βc(t−Tref/8) and kinetic-energy offset relative to300MeV. All131072 particles reach that station within the short interval. First-gap phase is checked on131016 identical crossing IDs;56 leading particles start beyond the25degree gap and do not cross it again during this interval. This is not particle loss. The second RF gap is not reached. Full-turn matching, both-gap voltage reconstruction, NAFF tunes and production runtime per turn remain unmeasured by this short test.

## Files and reproduction

LUMI campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-ipc-044cef873-20261130`. Job24169254 COMPLETED0:0,5:02 allocation; application/preflight coordinator workload297.76s. Raw H5/stat/rank logs remain with each variant. Verified compact evidence archive SHA256 `350653cf2e02490cfc426ef8e45bf9f28b9c3bf1649e249d88f5542763826e0e`; all analysis/workflow SHA entries were checked. Small source-audit files have a separate SHA manifest.

`run.sbatch`, `run_experiment.py`, `select_rank.py` and `device_probe.cpp` preserve the exact experiment and binding. The only compiled addition is the tiny HIP/MPI validation program (`CC -O2 -std=c++17 device_probe.cpp -o bin/device_probe`); OPALX was not rebuilt. `stage_submit.py` stages/submits once, rejecting partial or duplicate campaigns. Reproduction needs a new campaign/output name to preserve current results.

Local reduction/figures:

```sh
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-gpu-ipc-20261130/write_report.py
```

Remote reduction: load cray-python/3.11.7, set PYTHONPATH to `/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps`, then run `python analyse_remote.py` in the campaign root. No solver source, MPI barriers, production launch settings or existing results were modified by this experiment.
