# Short matched LUMI one-/two-GPU scaling

For this frozen RF90 case, **two active MI250 GCDs took 44.2% longer**: **130.6 s versus 188.3 s** for 11000 steps (220 ns, about 0.60 reference turn). Both runs used the same fence-patched native executable, identical inputs, and profiling disabled. This is a short-window measurement, not an extrapolation to a full ten- or 128-turn campaign.

## End-to-end measurements

| Measurement | One active GCD / one MPI rank | Two active GCDs / two MPI ranks |
|---|---:|---:|
| OPALX mainTimer wall maximum [s] | 130.6 | 188.3 |
| External srun wall time [s] | 131.36 | 189.07 |
| Main wall / 11000 steps [ms/step] | 11.873 | 17.118 |
| Approx. steady tracking slope [ms/step] | 11.20 | 15.12 |

The steady tracking slopes fit the integer-second console timestamps from steps 1000 through 10000; they are approximate, not fenced GPU solver timers. Main wall includes native startup and output; external wall additionally includes launch/finalization. Two-GPU speedup is 0.694 for this segment. There is one elapsed trial per GPU count, so no run-to-run confidence interval is claimed.

Independent diagnostic runs took 128.2 s (one GCD) and 188.5 s (two). They are **not** used to calculate the elapsed scaling ratio. Both use the same executable, with sampling enabled at every 100th solver call plus the first call; their local stage fences can perturb overlap and waiting.

## Per-solve load and timing

The raw CSV retains **111 sampled solves per rank**, with particles before/after migration and charged owned planes at each solve. It does not replace those time series with turn averages.

- In **84/111 samples**, at least 99% of the particles were on one rank.
- In **65/111 samples**, all particles were on one rank; in **64/111**, all charged owned planes were on one rank.
- The samples include the initial ring seam (9), slab-0 interior (74), half-ring boundary (18), and slab-1 interior (10). Interior means at least 99% of particles on that rank; shared-ownership direction identifies seam versus half-boundary.
- Each rank reaches all 131072 particles. Charged planes range from 0 to 130 per rank. Their **global sum is 129 or 130 and agrees exactly with the one-GPU run at all 111 sampled solves**.

The following values are the **mean of the maximum rank time at each sampled solve**, in ms/solve. The first 500 calls are omitted from this steady summary to exclude startup/initial redistribution; all raw samples and an inclusive `all_samples` summary are retained. There are 106 steady samples.

| Diagnostic stage [ms/solve] | One GCD | Two GCDs |
|---|---:|---:|
| Project (before + after migration) | 0.744 | 1.357 |
| Migration | 0.000 | 2.813 |
| Poisson total | 2.017 | 6.785 |
| Charge + field halos | 0.033 | 6.278 |
| Local transverse solve, including FFT | 1.984 | 2.020 |
| Completed full solver call | 3.206 | 8.863 |

The rank maximum is taken **before** averaging. For a stage s, the reported statistic is `mean_k(max_r(t_s,r(k)))`. Poisson time on each rank is charge-halo + local-transverse + field-halo time, then the rank maximum is taken. **These rows are not additive:** different ranks can provide the maxima of different stages, and MPI waiting can be attributed to different stages. They are not an additive decomposition of unprofiled elapsed time.

The local transverse scope includes active-slice work, packing, FFT plan management/transforms, and field writing. It separates that work from halo methods, but it is **not a pure FFT-kernel measurement**.

The data show both load imbalance and overhead in the distributed path. Local transverse work offers no overall mean reduction over this segment; when the work is shared, its median can fall (half-boundary: 1.34 ms on two GCDs versus 1.99 ms on one). The additional projection, migration and halo paths offset that benefit.

There is also a clear association with ownership changes. Among steady samples, 34 have a nonzero net per-rank population change: their median maximum-rank migration time is 9.04 ms and completed solve time 15.10 ms. For the other 72 samples, the corresponding medians are 0.906 ms and 6.84 ms. These are **net population changes, not measured packet/transfer counts**; zero net change alone cannot prove no transfers.

![Per-solve ownership, charged planes and diagnostic completed solver time](analysis/scaling-diagnostics.png)

## Identity, inputs and integrity

- OPALX source HEAD: `5c9f64624b302da4205a5e47bc02c6c6273cf5a1`.
- Actual IPPL dependency HEAD: `4f6530cced0d1319bd7397a148c707bbff7f778e`, plus the separate uncommitted fence-only change. Header SHA256: `59f4103b4f3f2098222d23edb16f0b11124094813714988cb9c7a718d3d7516f`.
- **One executable for all five launches**, SHA256: `714a773ca712c4049ba0be12a0ed04d4972dda27f6a93bc23633cdcc5d8c26ff`. Its hash was checked before each launch and after all runs. The native outputs embed the expected OPALX revision.
- Frozen 90 pi mm mrad, 300 MeV, 131072-particle RF deck, `PIPEMODE=NONE`, 128 x 128 x 763 mesh, batch size 128, 20 ps timestep, unchanged RF/particle file/lattice/reference path. Only `MAXSTEPS` changes to 11000 (100 for the smoke case). The four main decks have identical bytes. Shared lattice and particle files were compared byte-for-byte against the frozen originals after completion.
- Same module/compiler/backend environment, OMP/BLAS threads 1, one MPI rank per active GCD, `MPICH_GPU_SUPPORT_ENABLED=1`, **`MPICH_GPU_IPC_ENABLED=0`** throughout. Sampling is the intended difference between elapsed and diagnostic runs.
- All final snapshots have 131072 unique IDs, finite x/y/z/px/py/pz, the requested step count and physical time. All recorded particle counts remain 131072. No tracking errors or lost particles were found.
- One-/two-rank particles are compared by **source-file row**, using the frozen label NPZ, not raw rank-dependent IDs. The largest final position difference between the elapsed runs is 3.79e-8 m; 99th-percentile coordinate differences are below 9e-12 m. Full per-coordinate results and HDF hashes are in `analysis/summary.json`. No tolerance in the solver or physics was changed.

The candidate includes temporary opt-in diagnostics in the existing `FFT2D5Algorithm.cpp`, plus an environment-controlled existing timer-flag override in `Main.cpp`. Compiled source hashes and the exact diff are preserved. Both original source files were restored before tracking, and the OPALX working tree is clean afterward. The only remaining production diff is the separate IPPL fence header. The archived original benchmark executable and previous outputs remain unchanged.

## Placement and job evidence

Successful job **24252754** completed in **12 min 02 s**, exit 0, on `nid005036`, under existing LUMI project `project_465002453`. A fixed allocation reserved two MI250 GCDs throughout; the one-rank cases activated only one GCD, and two-rank cases activated both. This controls node/device placement but is not a billing comparison of separate one- and two-GPU allocations.

KFD queue metadata verifies physical GPU IDs **13395** and **1553** for the two MPI ranks. The one-rank diagnostic uses **13395**, matching rank 0 of the two-rank case. Slurm's per-task visibility can report local ordinal 0 on both ranks; that environment ordinal was not used as physical-device proof. Actual CPU affinity and GPU visibility are recorded in every case's `identity-rank-*.txt`. Brief read-only CPU-only metadata steps ran within this task's allocation; they made no GPU calls or fences. One occurred during the two-rank elapsed run, the others during diagnostics; they are an additional reason to treat this as an exploratory single-pair experiment.

Initial setup job **24252483** failed before tracking because OPALX rejects the IPPL `--timer-fences off` argument. That candidate and its output were preserved separately and are not part of the comparison. The corrected candidate disables `Timer::enableFences` through a temporary environment-controlled hook immediately after native IPPL initialization. The diagnostic guard and per-rank identity files verify the flag is false in every measurement. No cancelled or unrelated allocation was used; no unrelated jobs were modified.

## Files and reproduction

Remote experiment root:

`/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/scaling-20261204-native-timersoff`

Executable: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/scaling-20261204-native-timersoff/bin/opalx`

Elapsed inputs: `elapsed-np1/benchmark.in` and `elapsed-np2/benchmark.in` under that root. The corresponding diagnostic inputs are in `diagnostic-np1/` and `diagnostic-np2/`. Each case must run one directory below the shared lattice and particle file. Treat the existing case directories as archived outputs, not fresh rerun destinations.

Raw local data are under `data/`; full native probe records remain on LUMI. Local downloads contain the final bulk HDF5 snapshots, inputs/case metadata, native logs/timers, identities, binding evidence and sampled CSV files. The experiment batch script is `scaling-timersoff.sbatch`; it refuses to overwrite an existing candidate or started run and must be adapted to a fresh output root for a new campaign. Preserve the required `OPALX_FFA_SCALING_CHECK=1` environment hook when using this private candidate: the public CLI timer argument is unsupported in this revision.

Reproduce local analysis:

```sh
/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx-documents/prs/705/scaling-20261204/analyze_scaling.py \
  --data /Users/adelmann/git/opalx-documents/prs/705/scaling-20261204/data \
  --labels /Users/adelmann/git/opalx-documents/prs/705/scaling-20261204/emittance-90-source-labels.npz
```

Key files:

- `analysis/summary.json`: provenance, integrity checks, timings and final phase comparisons.
- `analysis/elapsed-summary.csv`: elapsed and diagnostic runs kept separate.
- `analysis/sampled-per-rank.csv`: raw per-sampled-solve particle/plane counts and stage times.
- `analysis/sampled-max-rank.csv`: rank maxima at each sampled solve.
- `analysis/max-rank-stage-summary.csv`: means, medians and p95 by physical region, plus inclusive and steady summaries.
- `analysis/net-ownership-change-summary.csv`: conditional timing association with net rank-population changes.
- `analysis/scaling-diagnostics.png`: inspected plot of the measured time series.
- `data/binding-evidence.txt`, `data/binding-one-gpu.txt`, `data/accounting.txt`, binary/source manifests and native case logs: placement and completion evidence.

## Limits

This demonstrates the configured short-window slowdown and changing load imbalance. It does **not** conclusively separate raw MPI transport, GPU packing/copies, synchronization/arrival skew, FFT planning, or individual FFT kernels. Halo scopes include local ghost handling and waiting, not pure wire-transfer time. The IPC setting was kept off and no alternative transport was benchmarked. Periodic sampling need not capture every planning/latency spike. Diagnostic stage fences can perturb overlap even though total diagnostic elapsed times are close to the elapsed runs.

There is one elapsed trial per GPU count on one node/placement; no statistical scaling confidence interval, multi-node scaling, full-ring/long-run performance estimate, or tune-accuracy claim is made. The evidence supports extra projection/migration/halo overhead combined with fixed-slab load imbalance as the distributed-path problem, but not a uniquely isolated low-level cause.

No commits, pushes, public comments or external PRs were made for this experiment. Docs, JSON, raw data and experimental instrumentation remain local/private; existing edits and frozen benchmark artifacts were preserved.
