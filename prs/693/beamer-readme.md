# PR #693 KV benchmark presentation

Main source: `2026-11-25-pr693-kv-benchmark.tex`.
Compiled deck: `2026-11-25-pr693-kv-benchmark.pdf` (19 slides).

The deck contains the reconstructed lattice; actual beam, mesh and diagnostic parameters; adopted choices where the Fig. 6 production input is missing; the paper/previous-build/PR #693 comparison; horizontal and vertical tune and shift tables; 4-, 6- and 8-turn cumulative fit windows; early/late four-turn checks; three footprint figures; runtime and reproducibility notes.

## Build the PDF

All figure and generated-table inputs are included. TeX Live / MacTeX with Beamer, Latin Modern, booktabs, tabularx and TikZ is sufficient:

```sh
cd ~/git/opalx-documents/prs/693
latexmk -pdf -interaction=nonstopmode -halt-on-error \
  -outdir=/tmp/pr693-beamer-build 2026-11-25-pr693-kv-benchmark.tex
cp /tmp/pr693-beamer-build/2026-11-25-pr693-kv-benchmark.pdf .
```

Keep LaTeX auxiliary files outside this repository.

## Data and generation

- `data/build-comparison.csv` joins the paper values, previous build and PR #693.
- `data/pr693-*.json` and `data/previous-*.json` are preserved analysis summaries; `data/case-*.json` stores the numerical inputs.
- `data/turn-window-summary.csv` and `.json` contain new postprocessing of the completed PR #693 probe histories. No tracking simulations were rerun.
- `generated/` contains editable LaTeX tables. `scripts/prepare_presentation.py` regenerates them and copies the completed source evidence from the local OPALX output directories. Its default paths match this workspace; the PDF itself builds without that checkout.
- `scripts/analyze_turn_windows.py` and `scripts/turn-windows.sbatch` reproduce the extra window analysis on LUMI. The estimator modules are included under `scripts/frequency-analysis/`; the batch script uses the frozen benchmark modules already on LUMI.
- `data/provenance.json` records source revisions, job IDs, references, creation date and evidence hashes. `data/presentation-qa.json` records the final build and content checks.

The original particle HDF5 histories remain at `/flash/project_465002453/2d5-PRAB-PAPER/pr693-20261124/benchmark` and its emittance subdirectories. Window analysis job 24015477 completed successfully in 56 seconds.

## Interpretation

“Four/six/eight turns” denotes the fit length after a two-particle-turn offset from each particle's first recorded probe crossing. These are fits to the same ten-turn simulations. The later four-turn check has a six-turn offset. Per-axis core cohorts are fixed to the full eight-turn quality-screened fit, and are not refiltered for shorter windows; the passing fractions are reported separately.

The headline OPALX values are central-bunch medians, whereas the paper's numerical endpoint estimator is incompletely specified. The bunch rms length, truncation, zero-current matching, macroparticle count, field-domain width, initial energy spread, longitudinal-field setting, record length and core selection are documented adopted choices. The illustrative dashed curves in the footprint figures interpolate the paper's theoretical peak with a Gaussian profile; they are not digitized theory curves from the paper.

The presentation and accompanying files remain in the PR-local folder requested by the user. The document catalog uses `date: null` for these PR-local entries, consistent with the existing PR records; the actual creation date is explicit in `data/provenance.json`. No unrelated TPS notes, drafts or PR300 files were changed.

## Validation record

The final 19-page PDF compiles without overfull boxes or LaTeX errors. All slides were rendered and inspected; the beam and turn-window tables were also inspected at full resolution. Numerical tables match the frozen summaries and the independently repeated window fits. All 31 presentation-owned assets have matching catalog hashes and the PDFs have Git LFS attributes.

The repository-wide validator reported 38 unrelated uncataloged PR300/TPS files already present or created concurrently outside this task. Those files were preserved. This does not prevent building or using this self-contained presentation.
