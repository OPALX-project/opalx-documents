# PR #705: LUMI ten-turn CSNS-FFA validation

Follow-up: the HIP unit-test failure recorded below was fixed and validated on one and two MPI ranks in commit `5c9f64624`, pushed to PR #705. See [HIP-REFERENCE-FIX.md](HIP-REFERENCE-FIX.md). The original tracking results and JSON provenance below remain unchanged.

Completed successfully: tracking job `24250289` and NAFF job `24250318`, both exit 0. Source checkout remains clean. Overall status: **physical run validated, with one remaining HIP unit-test failure**.

## Configuration

- OPALX commit `10a229c3ddd417f3ca915b74e1ff154848567a8d`; branch `codex/pr705-ffa10-20261204`.
- Executable SHA256: `f423cf1aefe24cafb94e654d4497f0e3e60769e692e236019e7255aff9a24669`.
- IPPL commit `4f6530cced0d1319bd7397a148c707bbff7f778e`; Kokkos 5.2.0; HIP gfx90a Release; build parallelism 20.
- One MPI rank on one MI250 GCD, 64 GB allocated host RAM, OMP_NUM_THREADS=1.
- 90 pi mm mrad, 300 MeV, 131072 macroparticles; transverse FFT2D5 self-fields; **PIPEMODE=NONE** as selected by the user. Longitudinal self-fields remain disabled.
- RF: two 60 kV gaps, initial rms kinetic-energy spread 0.6 MeV; MAXYPOWER=5; 20 ps timestep, 182825 steps; mesh 128 x 128 x 763; batch size 128.
- All original input-snapshot hashes verified. The production input is byte-identical to the prior RF baseline.

## Tracking and runtime

All 131072 particles survive every recorded time, including the final native HDF5 snapshot. Final phase-space values are finite; step count 182825; physical clock 3.65650000000806e-06 s. Final mean kinetic energy 300.000104564126 MeV and rms spread 0.602161672660 MeV.

OPALX mainTimer in timing.dat: **2048 s** total, **204.800 s per nominal turn**. Console mainTimer has higher precision (2048.06 s); the Slurm elapsed time, including launch, is 34:20.

Previous optimized one-GPU run: 311.500 s/turn. The new run uses **34.25% less wall time**, or **1.521x speedup**. This compares complete historical builds and is not an isolated PR-only A/B measurement; the dependency/build revisions also differ.

Final SDDS comparison covers 183 exactly shared output times. Maximum differences in rms x/y/s over those times are 9.00e-9 / 5.10e-10 / 2.24e-8 m, and mean energy differs by at most 1.30e-7 MeV. See final-statistics-comparison.json; values near zero are reported in absolute units as well as relative to each column's scale. No numerical tolerance was relaxed.

## Full-record NAFF comparison

Identical nafflib 2.1.1 and Hann order 2; unchanged preprocessing, quality cuts and source/library hashes; all available 79–81 consecutive station records; zero initial turns discarded; no padding. Match historical particles by source-file row, not rank-dependent particle ID. Six analysis workers agree with serial check fits; no NAFF exceptions or fallback events. Analysis time 40.5 s, Slurm elapsed 52 s.

The endpoints below are **minimum accepted tunes in the initial longitudinal core |s| < 0.15 m**, evaluated separately in each plane. They need not belong to the same particle.

| Quantity | Previous one-GPU baseline | PR #705 | Difference |
|---|---:|---:|---:|
| Core Qx | 2.907204382861 | 2.907204179405 | -2.035e-07 |
| Core Qy | 2.471005648233 | 2.471006453350 | +8.051e-07 |
| Core delta Qx | -0.325950684579 | -0.325950888035 | -2.035e-07 |
| Core delta Qy | -0.342210702153 | -0.342209897036 | +8.051e-07 |

Bare tunes are Qx=3.233155067440, Qy=2.813216350386.

| Paired accepted-particle tune differences | Horizontal | Vertical |
|---|---:|---:|
| Median absolute | 2.561e-08 | 5.049e-08 |
| 95th percentile absolute | 1.313e-07 | 1.868e-07 |
| Maximum absolute | 1.396e-05 | 9.373e-06 |
| Accepted particles (unchanged from baseline) | 130397 | 131054 |

The footprint reproduces the prior ten-turn baseline closely. This does not establish convergence with timestep or turn count, and does not resolve the broader footprint discrepancy with Zhou et al., whose approximate digitized hull is overlaid for context.

![Ten-turn RF footprint](results/naff-footprint-90-rf.png)

## GPU and MPI checks; remaining failure

FFT2D5 algorithm, slice-grid, slice-Poisson and two-rank solver tests pass. Native ten-step startup runs with the full particle population pass on one and two ranks; matching by source row gives a maximum coordinate difference of 3.33e-16.

**ReferencePathTest.LargePathsHaveOrderedPrefixesAndExactBoxes fails on HIP at TestReferencePath.cpp:272:** an exact ASSERT_EQ compares 2.2979463382738562e-9 with 2.2979463382738558e-9, a difference of one FP64 ULP (relative 1.80e-16). The assertion aborts this test, so its later prefix/box checks were not executed. The other three reference-path tests pass. Neither PR source nor test tolerances were changed. This is a remaining test failure, not an all-tests-passed result.

## Locations and artifacts

Remote checkout:
`/flash/project_465002453/opalx-pr705-20261204`

Remote benchmark root:
`/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204`

Executable: `bin/opalx` under that root. Input: `run/benchmark.in`; run from `run/` because shared lattice and particle files are one directory above. Native HDF5 snapshots and station records remain on LUMI. Input provenance and all original SHA256 manifests remain there.

Local results include summary.json, particle-tunes.csv.gz, tracking-statistics.csv, extreme-traces.npz and PNG/PDF footprint figures. Reproducible analysis and validation scripts are alongside this report. For the original tracking validation, no source commits, pushes or PR comments were made.
