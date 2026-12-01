# LUMI 2D5 / PRAB optimisation archive

Captured 2026-12-01. This is the single archive for the optimisation work associated with [OPALX PR #700](https://github.com/OPALX-project/OPALX/pull/700), stored with the PRAB material under PR #693 as requested. Existing presentations, figures and canonical analysis helpers are not copied again.

## Contents

- 34 workflow/note collections; 2314 logical files reference 1102 unique contents.
- All 295 frozen input checks passed. About 1.09 GiB of logical files occupy 83.7 MiB before Git LFS compression.
- Active inputs for 50, 70 and 90 pi mm mrad, frozen experiment inputs, Slurm/configuration files, analysis scripts, result tables, provenance and important experiment notes.
- Byte-identical files are stored once. `manifest.json` maps every original filename and LUMI/local source location to its canonical stored file and SHA-256. Different historical versions are retained.
- Raw particle HDF5, executables, build/dependency trees, large traces, logs and repeated chronological handoffs remain outside this archive.

## Start here

- [Shared active lattice](inputs/active/lattice.in)
- [50 production input](inputs/active/emittance-50/emittance-50-prod.in)
- [70 production input](inputs/active/emittance-70/emittance-70-prod.in)
- [90 production input](inputs/active/emittance-90/emittance-90-prod.in)
- [Active Slurm launcher](slurm/active/emittance-50/run.sbatch)
- [Shared DBA/Laskar NAFF analysis](../scripts/analyze_naff_full10.py)
- [Native timing.dat reader](scripts/active/analysis/read_timing.py)

The `active` collection records the current project files. For an exact historical comparison use the matching frozen campaign, not the active decks. Native input files retain their original bytes and relative include layout when materialized.

## Verify and restore

```bash
python3 materialize.py --verify
python3 materialize.py --list
python3 materialize.py --case active --output /tmp/prab-active
```

Run these commands from this directory. `materialize.py` restores original filenames from the deduplicated store, refuses conflicting overwrites and writes a receipt. It never submits a job. Python standard library is sufficient for verification/restoration; the analysis scripts additionally require their recorded NumPy/pandas/h5py/matplotlib/NAFF environment. For OPALX-related local analysis use `~/.venv-h6`.

## Repeat an existing one-GPU profile

The tested original workspaces are under `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks`. The frame comparison uses `frame-transform-20261130`; the rejected experiments use `candidate-selection-20261201` and `candidate-buffer-reuse-20261201`. Keep these frozen originals unchanged.

On LUMI, in a fresh replay directory, copy the original `bin/` and `overlay/` when present. For a rebuild also copy its frozen `src/` and reuse its verified `deps/` target. Then materialize the selected campaign with `--relocate`. Only Python/shell/Slurm workflow paths are relocated; physical input bytes and source/input checksums remain unchanged. Workflow checksums are regenerated, and the receipt records changed workflow hashes.

```bash
# Run on LUMI after placing this archive checkout there:
original=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130
replay=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-replay-NEW
test ! -e "$replay" && mkdir -p "$replay"
cp -a "$original/bin" "$replay/bin"
test ! -d "$original/overlay" || cp -a "$original/overlay" "$replay/overlay"
python3 materialize.py --case frame-transform-20261130 --output "$replay" --relocate
cd "$replay"
sha256sum --check inputs.sha256 workflow.sha256
sbatch profile.sbatch
```

This reuses the exact previously validated executables; it does not claim a fresh build/test. Inspect the restored Slurm script and account/time limits before submission. For a fresh build, also restore the frozen source/dependency setup and use the recorded successful build/test launcher; recovery scripts are retained because some initial historical launchers failed. Do not interpret an initial failed launcher as the final successful recipe. Original `prepare_remote.py` scripts can reuse an existing submission, so do not point them at an immutable original when requesting a new run.

Full 100-turn NAFF uses the final `analyse_100turn.py` in the `turn100-gpu1-044cef873-20261130/analysis/naff100-20261201` collection. Keep its raw-data reference to the original production folders; change only the analysis working/output directory in a new Slurm submission. The raw station HDF5 is intentionally not duplicated here. The frozen `dba-nafflib-source.tar.gz` and library hashes are included.

## Interpretation and decisions

- Prefix/hierarchy, general Enge recurrence, retained particle scratch, zero-field/monitor skips, aperture transforms, bounded FFT plans and frame-aware FFA/RF accumulation are retained changes. See the [source checkpoint](https://github.com/OPALX-project/OPALX/tree/044cef873c0ba2824f12588ecbfc751edef20655/unit_tests/SpaceCharge/benchmarks/prab-performance) for the earlier consolidated history; it is not duplicated here.
- Team-per-element candidate selection was rejected: higher occupancy did not produce a repeatable runtime improvement and greatly increased traffic. Buffer-only candidate reuse also gave no meaningful gain and was reverted. Their files are historical experiments, not the current production implementation.
- Compare clean timings with both optional profiling variables unset. Profiling adds completion fences; inclusive parent/child timers overlap. Kernel-time shares are neither occupancy nor percent of peak throughput. Counter samples 5–10 can precede warmup; no quantitative roofline was established.
- The full 100-turn runs use the older 044cef873 executable. Their NAFF estimates have lower acceptance than 10-turn estimates, and Zhou vertical values are approximate digitized footprint minima. They do not validate every later source change.
- The latest source fixes/formatting are in PR #700; source and dependency fingerprints in each archived request define the historical executable used for each measurement.

## Focused optimisation notes

- [Frame-transform comparison](notes/frame-transform-20261130/readme.md)
- [Rejected team experiment](notes/candidate-selection-20261201/readme.md)
- [Reverted buffer-only experiment](notes/candidate-buffer-reuse-20261201/readme.md)
- [Roofline/counter readiness](notes/candidate-buffer-reuse-20261201/roofline-readiness.md)
- [Final warm GPU timing attribution](notes/local-prab-post-frame-breakdown-20261201/readme.md)

## Notes and scripts by collection

| Collection | Origin | Important note |
|---|---|---|
| `active` | lumi | [README.md](notes/active/readme.md) |
| `candidate-buffer-reuse-20261201` | lumi | [README.md](notes/candidate-buffer-reuse-20261201/readme.md) |
| `candidate-selection-20261201` | lumi | [README.md](notes/candidate-selection-20261201/readme.md) |
| `enge-recurrence-89288ced6-20261130` | lumi | [analysis/results/enge-recurrence-50-24147655/summary/README.md](notes/enge-recurrence-89288ced6-20261130/analysis/results/enge-recurrence-50-24147655/summary/readme.md) |
| `enge-workspace-044cef873-20261130` | lumi | [README.md](notes/enge-workspace-044cef873-20261130/readme.md) |
| `external-timers-89288ced6-20261130` | lumi | See manifest and scripts |
| `field-skips-89288ced6-20261130` | lumi | [analysis/results/field-skips-50-24146147/summary/README.md](notes/field-skips-89288ced6-20261130/analysis/results/field-skips-50-24146147/summary/readme.md) |
| `frame-transform-20261130` | lumi | [README.md](notes/frame-transform-20261130/readme.md) |
| `full10-044cef873-20261130` | lumi | See manifest and scripts |
| `geometry-89288ced6-20261129` | lumi | See manifest and scripts |
| `gpu-hw-044cef873-20261130` | lumi | See manifest and scripts |
| `gpu-ipc-044cef873-20261130` | lumi | [analysis/results/README.md](notes/gpu-ipc-044cef873-20261130/analysis/results/readme.md) |
| `hierarchy-opt-89288ced6-20261129` | lumi | See manifest and scripts |
| `master-89288ced6-20261129` | lumi | [README.md](notes/master-89288ced6-20261129/readme.md) |
| `scratch-reuse-89288ced6-20261130` | lumi | [analysis/results/scratch-reuse-50-24148547/summary/README.md](notes/scratch-reuse-89288ced6-20261130/analysis/results/scratch-reuse-50-24148547/summary/readme.md) |
| `tracker-opt-89288ced6-20261130` | lumi | [known-baseline-failure/README.md](notes/tracker-opt-89288ced6-20261130/known-baseline-failure/readme.md) |
| `turn10-gpu2-044cef873-20261130` | lumi | [analysis/results/two-gpu-scaling/README.md](notes/turn10-gpu2-044cef873-20261130/analysis/results/two-gpu-scaling/readme.md) |
| `turn100-gpu1-044cef873-20261130` | lumi | [analysis/naff100-20261201/report/README.md](notes/turn100-gpu1-044cef873-20261130/analysis/naff100-20261201/report/readme.md) |
| `whole-profile-89288ced6-20261130` | lumi | [summary/README.md](notes/whole-profile-89288ced6-20261130/summary/readme.md) |
| `local-prab-geometry-profile-20261129` | local | [README.md](notes/local-prab-geometry-profile-20261129/readme.md) |
| `local-prab-field-skips-20261130` | local | [README.md](notes/field-skips-89288ced6-20261130/analysis/results/field-skips-50-24146147/summary/readme.md) |
| `local-prab-post-skip-profile-20261130` | local | [README.md](notes/field-skips-89288ced6-20261130/analysis/results/post-skip-profile-50-24147062/summary/readme.md) |
| `local-prab-enge-recurrence-20261130` | local | [README.md](notes/enge-recurrence-89288ced6-20261130/analysis/results/enge-recurrence-50-24147655/summary/readme.md) |
| `local-prab-scratch-reuse-20261130` | local | [README.md](notes/scratch-reuse-89288ced6-20261130/analysis/results/scratch-reuse-50-24148547/summary/readme.md) |
| `local-prab-whole-profile-20261130` | local | [README.md](notes/whole-profile-89288ced6-20261130/summary/readme.md) |
| `local-prab-tracker-opt-20261130` | local | [README.md](notes/tracker-opt-89288ced6-20261130/summary/readme.md) |
| `local-prab-gpu-hardware-profile-20261130` | local | [README.md](notes/local-prab-gpu-hardware-profile-20261130/readme.md) |
| `local-prab-one-gpu-breakdown-20261130` | local | [README.md](notes/local-prab-one-gpu-breakdown-20261130/readme.md) |
| `local-prab-enge-workspace-20261130` | local | [README.md](notes/enge-workspace-044cef873-20261130/readme.md) |
| `local-prab-frame-transform-20261130` | local | [README.md](notes/frame-transform-20261130/readme.md) |
| `local-prab-candidate-selection-20261201` | local | [README.md](notes/candidate-selection-20261201/readme.md) |
| `local-prab-candidate-buffer-reuse-20261201` | local | [README.md](notes/candidate-buffer-reuse-20261201/readme.md) |
| `local-prab-post-frame-breakdown-20261201` | local | [README.md](notes/local-prab-post-frame-breakdown-20261201/readme.md) |
| `local-prab-100turn-naff-20261201` | local | [README.md](notes/local-prab-100turn-naff-20261201/readme.md) |

The archive is input/workflow preservation, not an offline container image. Frozen LUMI source, dependency, executable and raw-output locations are required for exact rebuilds or raw-data reanalysis. No new simulation, job submission, source patch or numerical tolerance change was performed while collecting it.

Local historical scripts can import sibling campaign helpers. Materialize those referenced `local-prab-*` collections into sibling directories under a clean OPALX checkout’s `output/` when reproducing local staging/report generation. The archived frozen staging payload is preferable to rebuilding a historical trial from a later working tree.
