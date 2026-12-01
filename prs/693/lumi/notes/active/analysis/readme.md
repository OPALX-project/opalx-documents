# PRAB Python analysis

This directory holds current tune/paper analysis and versioned historical scripts. No tracking run is launched by the quick commands. The completed ten-turn PR693 data are linked read-only by convention through cases/emittance-50,70,90 to ../emittance-XX/completed-results. Original PR693 runs are preserved under /flash/project_465002453/opalx-pr693/benchmark; other historical runs remain in attic. Current generated files stay under this directory.

Run from this directory (the wrapper uses ~/.venv-h6 and archived scientific Python dependencies):
```sh
bash run.sh summary
bash run.sh plots
bash run.sh tables
```

- summarize.py -> results/core-tune-summary.csv/json: accepted central-bunch |s_initial|<0.15m Qx/Qy minima, medians, maxima, shifts and horizontal paper comparison. Maximum depression means bare tune minus minimum accepted tune, not maximum numerical tune.
- plot_footprints.py -> figures/*.pdf/png and data/max-depression-slices-XX.csv: minimum accepted Qx in each initial0.25m slice plus all accepted joint Qx/Qy particle footprints. Same eight-turn fits and validity cuts; approximate visible-color paper hulls overlaid without rescaling. A single extreme is sensitive to fitted outliers and population size. Blue circle marks bare tune; no right-panel reference lines/grid. --cases DIRECTORY can select another three-case CSV collection.
- generate_tables.py -> generated/*.tex: frozen4/6/8-turn median tables and horizontal median differences from the paper. These retain medians deliberately; they are not tables of extreme depression.
- tune_analysis.py: full particle frequency estimator and probe/HDF5 reader; reference.py/reproduce.py supply the independently reconstructed lattice and reference optics.
- analyze_tunes.py: underlying full raw-history analysis, writing into the supplied directory. Use reanalyze.py rather than invoking this on an archived case.
- analyze_turn_windows.py: original fixed-cohort4/6/8/late4-turn sensitivity refits; invoked by reanalyze.py --turn-windows.
- verify_tune_analysis.py, validate_tune_pilots.py, check_bare.py, check_soak.py: original diagnostic scripts.
- data/: frozen original paper/core summaries, turn-window summaries, digitized hull CSV and provenance, and newly generated slice minima.
- legacy/: copied Python scripts from historical benchmark versions, including old build comparisons and preparation helpers. Preserved for provenance; their old absolute path assumptions are not updated, and some write to their arguments. Use current wrappers for normal work.

## Full raw-data refit (batch)
```sh
sbatch refit.sbatch
sbatch refit.sbatch --turn-windows
```
This submits analysis only, not tracking. It reads original PROBE histories and writes a fresh results/refit-TIMESTAMP/emittance-XX workspace, preserving source runs. CPU/memory-heavy raw fitting belongs in a batch job. --out supplies a new, nonexistent destination. After refitting, use `bash run.sh plots --cases /absolute/path/to/results/refit-TIMESTAMP` and similarly `summary --cases ...` to analyze the new CSVs. Tables continue to use the explicitly frozen data/ summaries.

Paper: Zhou et al., PRAB29,113301(2026), DOI10.1103/q1xb-z29j, Figure6, CC BY4.0. The paper does not specify its PIC core-tune extraction statistic; neither our median nor a single minimum is confirmed to match its estimator. Paper numerical vertical PIC targets are unspecified.

Archived original filenames/layout are intentionally retained behind cases/ links for historical-analysis compatibility; active tracking inputs use the new CASE-{cof,prod,zero,smok}.in layout. No full refit or tracking job was submitted during setup. analysis-provenance.json records copied script hashes and adaptations. See validation.json for checks run.

Validation: `bash run.sh check` verifies original sixCSV hashes, core statistics against frozen summaries, all144slice minima/counts, script compilation/imports and shell syntax. `legacy/digitize_paper_hulls.py` preserves the original approximate Figure6 hull extraction script; its original raster/PDF paths are historical and require adjustment if rerun.

## Native OPALX timing

Active run launchers use direct srun; the timing wrappers have been moved into ../attic/before-direct-srun-20261126/. Run `bash run.sh timing` to summarize original six tracking cases from timing.dat. read_timing.py parses all native timer rows and uses mainTimer wall maximum. Average wall time per turn includes initialization and warmup; it is not the previous post-first-turn metric or external srun wall time. analyze_tunes.py, validate_tune_pilots.py and check_soak.py now read native timing files. Successful tracking is checked from COMPLETED where present and existing step/statistical diagnostics; the Slurm launcher writes COMPLETED only after successful srun. COF-only execution does not generate timing.dat in this build, so its timers remain in run.log. Frozen historical legacy/ scripts may retain their original dependencies; use current entry points.

## Initial particle labels

The three analysis-only files are emittance-50-source-labels.npz, emittance-70-source-labels.npz and emittance-90-source-labels.npz in this directory. Generated by prepare_tunes.py (legacy copy retained), not OPALX. They map particle IDs/source rows to initial longitudinal position and normalized actions for slicing/core selection. All three currently have identical hashes because their Sobol sampling and normalized labels are identical; physical particle files still differ by emittance. They are named separately to keep provenance explicit. Active analyze_tunes.py chooses the central filename from the case emittance, with --labels as an explicit override; reanalyze.py passes it and no longer stages case-local labels. Archived original labels remain untouched. SHA256SUMS here includes all three label files; active tracking checksums no longer include them.
