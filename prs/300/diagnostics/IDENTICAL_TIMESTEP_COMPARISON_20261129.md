# Experiment 3: identical-timestep merge comparison

29 November 2026. With identical timestep schedules, old and merged Experiment 3
trajectories agree to roundoff on both one and two MPI ranks. The previously
observed micrometre-scale differences disappear in this control.

## Purpose and configuration

The original deck uses `EMISSIONSTEPS=8`. Its selected birth-time span gives an
emission timestep of 921.823140060448 fs, followed by `TRACK DT=1000 fs`.
On the final emission step (global step 130), the old branch calls `selectDT()`
after emission and advances the clock/reference by 1000 fs although particle
transport uses the shorter accepted interval. The merged tracker retains
master's accepted duration until the step ends, then changes timestep on the
next step. The resulting clock difference is 78.176859939552 fs. Birth records
and fractional first-kick durations are unchanged.

To remove that transition, both control decks set
`TRACK DT=9.21823140060448012e-13 s`, equal to the emission timestep. This is the
only deck change: `EMISSIONSTEPS=8`, seed 42, mesh 16×16×16, 10,000 primaries,
and 1,297 witnesses per species remain unchanged. Both versions run 160 steps
to 147.491702409672 ps with `--info 4`, on one and two MPI ranks, OMP1.
These are local GCC15/Kokkos SERIAL runs, not new GPU/OpenMP validation.

The saved old executable predates the cutoff/parser fixes; it is not presented
as an exact build of the pre-merge tip. Before this control, it reproduces the
saved original-schedule `cutoff-20261122-n1` reference bitwise in all stored
particle phase-space components, IDs, charges, species, clocks and steps.
The shorter fixed-step run introduces no new outside-window witness condition.
This establishes its equivalence for this experiment, not for arbitrary decks.
The merged executable contains merge `8e98d11e7`, built before that commit.

## Comparison and results

Match immutable IDs within each old/merged rank pair and require exactly equal
H5 `TIME` and `GlobalTrackStep`. Reconstruct lab positions and momenta from the
moving reference frame using `RefPartR` and the constant `RefPartP` orientation
of this straight reference orbit. Raw H5 coordinates alone omit the different
reference poses; `TaitBryantAngles` is not populated by this writer. The one-rank
birth-frame reconstruction is checked against every input birth and fractional
first-step drift. No interpolation, extrapolation, synthetic birth samples or
clock relabeling enters this comparison.

All 160 primary timestamps match exactly. Each species/rank pair has 44,007
matched witness samples, with equal clocks, steps, IDs and emission counts.
All 10,000 primaries and 1,297 witnesses per species survive with finite phase
space. Birth ID labels differ across MPI sizes under the existing rank-strided
allocator; this comparison does not remap identities between rank counts.

Maximum Euclidean differences over all matched samples are:

| Species | MPI ranks | max position difference [m] | max momentum difference divided by mc |
| --- | ---: | ---: | ---: |
| Electrons | 1 | 6.560673e-16 | 1.377000e-13 |
| Positrons | 1 | 1.188817e-15 | 2.203348e-13 |
| Electrons | 2 | 5.996356e-16 | 1.351455e-13 |
| Positrons | 2 | 6.642977e-16 | 1.235290e-13 |

The differences are consistent with floating-point roundoff. Under this fixed
schedule, the rest of the merge/build changes produces no resolved trajectory
change in Experiment 3. This isolates the schedule transition as the cause of
the earlier discrepancy for this case. It does not establish timestep, mesh or
window convergence, validate every emission schedule, or justify restoring the
old post-emission `selectDT()` call. No production timestep or numerical
tolerance changes were made.

## Reproduction and evidence

All paths below are relative to `/Users/adelmann/git/opalx-beambeam`:

- Run root: `sandbox/experiment-3/results/timestep-isolation-20261129/`.
  Subdirectories: `old-original-control`, `old-fixed`, `merged-fixed`,
  `old-fixed-n2`, `merged-fixed-n2`. Each preserves the deck, input files,
  `opalx.log`, H5 output and nonempty `timing.dat`.
- Plot: run-root `comparison/identical_timestep_differences.png` and `.pdf`.
  Panels show maximum lab-frame position and normalized-momentum differences
  versus physical time, separately for electrons and positrons, on 1/2 ranks.
- Data: `comparison/summary.csv`, `time_summary.csv`, per-ID compressed CSVs,
  and `provenance.json` with executable/deck/H5 hashes and birth checks.
  `old-original-control/reference_comparison.csv` records the bitwise control.
- Run-root `STATE.md` records launch settings and reproduction commands.
  Analysis: `sandbox/experiment-3/scripts/analyze_identical_timestep.py`, using
  the lab-frame loader in `compare_merge_physical_time.py`.
- Old executable: `tmp/cutoff-validation-20261122/reference/opalx-before-cutoff`,
  SHA256 `5ce041a6c1be6ac496a3a813c82ee218f125354b1d7abaa146ac253e42e6a243`.
  Merged executable: `build_gcc/src/opalx`, SHA256
  `82bf4cfaa07e34ef85718d0357a52cce63d701589537b8a2cca4281e7c2051a4`.

Recreate the comparison from the preserved run outputs:

```sh
cd /Users/adelmann/git/opalx-beambeam
OMP_NUM_THREADS=1 MPLCONFIGDIR=/tmp/pr300-matplotlib XDG_CACHE_HOME=/tmp/pr300-fontcache \
  /Users/adelmann/.venv-h6/bin/python sandbox/experiment-3/scripts/analyze_identical_timestep.py \
  --root sandbox/experiment-3/results/timestep-isolation-20261129
```

The scripts/results remain in master's ignored sandbox; no simulation-source
changes or additional code commits were needed for this control.
