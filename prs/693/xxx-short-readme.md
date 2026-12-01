# Full ten-turn tune analysis with DBA NAFF

The editable `xxx-short.tex` and `xxx-short.pdf` use the existing Beamer style and eight pages, within the ten-page limit:

1–2. Machine parameters and adopted RF/beam settings.
3. Exact normalized signals, Laskar NAFF implementation and acceptance.
4. One comparison of RF maxima with Zhou and the current custom fits, followed by the no-RF custom/NAFF comparison and native timings.
5. Particle-by-particle NAFF/custom frequency differences on common accepted IDs.
6–8. New full-run NAFF KV footprints for 50/70/90 pi mm mrad, with the approximate Zhou hull and no-RF reference.

## Method and controlled comparison

The frequency estimator is the unchanged `nafflib 2.1.1` Python source used for DBA, called as `nafflib.tune(signal, window_order=2, window_type="hann")`. Every library source file is verified against the DBA copy. The source is included in `data/naff-full10-20261128/dba-nafflib-source.zip`; hashes and numerical dependency versions are recorded with the new results. The library supplies its own second-order Hann window, FFT seed and default refinement tolerances. This replaces the custom padded FFT/seven-Newton-step estimator. No expected tune or paper result enters peak selection.

To isolate frequency extraction, retain the PRAB momentum-dependent closed-orbit subtraction, periodic Twiss normalization, complex betatron signals and arithmetic mean removal. All available consecutive records from the completed ten-reference-turn interval are used: N=79,80,81; no initial discard, padding or truncation of the trajectory. The library internally uses a 64-point FFT seed for these lengths and refines using the full windowed signal. With the unchanged complex-signal orientation, Q=-8f. DBA used real positions and the library's real-signal conjugate handling; here complex input follows the library's complex branch. The public frequency estimator and Hann order are the same, while the PRAB signal construction is retained.

Acceptance remains coherence>0.35, |Q-Qphase|<0.05 and 16/N<Q<4-16/N. The phase estimate is the independent unwrapped complex phase slope. For the controlled comparison, evaluate coherence at the NAFF frequency using the previous sin^4(pi*j/(N-1)) weights. Also save coherence using the library's native Hann weights as a diagnostic. That diagnostic does not silently replace the acceptance definition. The library window is proportional to [1+cos(2*pi*(j-c)/N)]^2, with c=N/2-1 for even N and (N-1)/2 for odd N.

Report maximum depression as minimum accepted Q in |initial s|<0.15 m minus the magnetic-only COF bare tune (3.2331550674,2.8132163504). Slice profiles use 0.25 m initial-s bins. No median estimator is used. Each method's accepted maximum is compared, and per-particle differences plus maxima on common accepted IDs are retained to separate frequency changes from acceptance changes. Extrema can depend on rare, low-action particles; the fit does not establish stationarity or mesh/timestep convergence.

The producer also checks nine synthetic off-bin negative-frequency signals at all three record lengths, source identity, serial/worker equality and unchanged phase estimates. The local control `local-old-extreme-naff-check.csv` compares NAFF with/without arithmetic mean removal on the 24 previous-extreme plane traces; the largest difference is below 1.1e-8. This control is restricted to those traces.

All twelve maxima retain the same particle IDs with both estimators. The largest change in maximum depression is 0.00164254; the largest paired 95th-percentile absolute difference is 0.000680345. Across all cases/planes, 20 acceptance flags change, without changing those extrema. The library-window coherence diagnostic changes no coherence-threshold decisions for this dataset. These observations support stability with respect to this estimator replacement, rather than general numerical convergence.

## Scientific runs and sources

LUMI analysis job 24092607 refits RF tracking jobs 24065128/24065129/24065130 and no-RF jobs 24039424/24039425/24039426; no new tracking. The same executable f8ac635389152f906f0df022978e6a834e671ba0, SHA256 cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c, tracked 131072 particles for ten nominal turns using 182825 steps of 20 ps and two MPI ranks/two GPUs.

RF inputs use two 60 kV,0.05 m hard-edge gaps at azimuth25/205deg, h=1,2.734856 MHz,zero synchronous phase and 0.6 MeV rms kinetic-energy spread. The no-RF inputs have zero initial spread. RF and spread therefore change together. Both have Gaussian sigma_s=1.5 m,4sigma cut, energy-dependent zero-current KV launch, MAX_Y_POWER=5, FFT2D5 ORIGINAL with longitudinal self-fields off, and a 128x128x763 full-ring mesh (about128 cells across the initial12 m bunch). Both production diagnostic cadences are STATDUMPFREQ=STEPINFOFQ=1000.

The current custom full-run analysis24090654 remains unchanged in `data/full10-20261128/`, and earlier eight-turn data/figures also remain. The immediately preceding deck is preserved with hashes in `drafts/before-naff-20261128/`; older user edits remain in `drafts/before-rf-production-20261128/`.

New summary tables, diagnostics, extreme/disagreement particle records, native winner traces, library provenance and plotting evidence are in `data/naff-full10-20261128/`. Large paired/per-particle CSVs and native HDF5 remain on LUMI under `/flash/project_465002453/2d5-PRAB-PAPER/analysis/results/naff-full10-20261128/`. Each new figure PDF is checked against the native producer manifest.

Zhou's horizontal PIC core tunes are reported numerically on page12. Vertical values are approximate minima of the previously digitized visible-color Fig.6 hull, relative to2.813; the paper does not tabulate vertical PIC cores and calls the vertical coordinate z. Original image resolution is about0.0026 tune/pixel; the70-case color-threshold sensitivity reaches about0.010 tune. These extraction statistics differ. Hull evidence stays in `data/zhou-fig6-*` (CC BY4.0).

## Runtime and separate timing figure

Simulation timings are unchanged by refitting: native timing.dat mainTimer Wallmax divided by nominal tracked turns gives RF1200/1192/1185 s/turn and noRF1162 s/turn for every case, including startup and diagnostics. These are tracking runtimes, not NAFF analysis costs.

The existing `figures/timing/timing-histogram.pdf` stays outside the presentation and is unchanged. Its two pages show aggregate timer-value histograms and the largest inclusive component timers per turn. The294 observations are49 named timers per case/configuration; they are not per-step or per-turn timing samples. Nested timers cannot be added.

## Reproduction

From this directory, validate bundled evidence and regenerate the editable tables, then rebuild:

```sh
~/.venv-h6/bin/python scripts/update_short_naff.py
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=/tmp/pr693-naff-short xxx-short.tex
cp /tmp/pr693-naff-short/xxx-short.pdf xxx-short.pdf
~/.venv-h6/bin/python scripts/catalog_rf_short.py
```

The generator preserves edits to the main TeX. `scripts/analyze_naff_full10.py` is the native producer; `scripts/analyze_naff_full10.sbatch` documents the LUMI analysis environment/allocation. It imports the unchanged audited full-run loader and helper modules in the LUMI `analysis/` directory, directing the new fit callback to separate NAFF outputs. The existing raw runs and custom reference CSVs are required for a refit. The batch job uses CrayPython3.11.7 plus isolated `analysis/naff-python311-deps` and exact DBA source in `analysis/naff-dba-deps`; it leaves the earlier Python3.6 environment untouched. A rerun writes the same NAFF results directory, so preserve it first if retaining the prior analysis is required.

`scripts/check_naff_controls.py --helpers /path/to/audited/analysis` reproduces the synthetic and mean-removal controls using the six bundled winner-trace files. Run it with the verified DBA NAFF package/dependencies on PYTHONPATH; `--output` can direct its CSV to a temporary directory. Full native tracking is unnecessary for this control. LUMI job24092607 completed with exit0 in5min14s; the producer reports304.3s of analysis work, separate from the original tracking runtimes.

Active assets/scripts use `data/rf-production-60kv-20261127/checksums.sha256`, relative to this directory. QA is in `data/short-presentation-qa.json`. Historical generators/checksums describe their archived results. Pre-existing repository-wide catalog errors are recorded separately from scoped presentation checks.
