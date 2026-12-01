# Short RF comparison: full ten-turn records

`xxx-short.pdf` and editable `xxx-short.tex` contain ten pages in the original Beamer style, updated 28 November 2026:

1–2. Machine parameters, adopted beam/RF choices and actual production settings.
3. Exact tune-analysis procedure, signals, window, frequency extraction, cuts and maximum estimator.
4. Primary comparison from the complete ten-reference-turn records: RF, no RF and Zhou, with native runtime per turn.
5–7. Separate full-run figures for 50/70/90 pi mm mrad, showing RF density, the accepted no-RF point hull and the approximate Zhou hull.
8–10. The existing eight-turn RF figures as a separately labeled reference window.

The original user-edited source/PDF/README/QA are preserved in `drafts/before-rf-production-20261128/`, with verified `snapshot.json` hashes. The actual runs used two 60 kV gaps, replacing the old 50 kV note. The full presentation and unrelated PR records are unchanged. There is no separate runtime/scope slide or shorter-window fit-quality slide.

## Full-run analysis

LUMI analysis job 24090654 refits the existing RF jobs 24065128/24065129/24065130 and no-RF jobs 24039424/24039425/24039426. It performs no new tracking. All six native inputs, completed-run phase space, particle counts, physical durations, probe order and binary hashes pass. Each case tracks 131072 particles for ten nominal reference turns using 182825 steps of 20 ps. Both configurations use the same binary, source f8ac635389152f906f0df022978e6a834e671ba0, SHA256 cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c.

The primary analysis uses every available consecutive record from each particle: N=79, 80 or 81, with no initial discard and no padding. Different counts reflect the fixed ten-reference-turn stop and the particles' initial positions/flight times. Records are grouped by N for the same Fourier estimator. Momentum-dependent closed-orbit subtraction and Twiss normalization produce complex transverse signals; the complex mean is removed and a sin^4 window applied. An FFT padded to 8N locates the strongest non-DC signed peak, followed by seven bounded Newton refinements. Q=-8f converts spatial frequency to tune. An independent unwrapped-phase slope checks the branch.

Acceptance requires coherence>0.35, |Q-Qphase|<0.05 and a two-cycle separation from DC/Nyquist: 16/N<Q<4-16/N. Coherence is the coherent Fourier amplitude divided by the sum of weighted signal magnitudes. The central table reports the minimum accepted tune in |initial s|<0.15 m minus the magnetic-only COF bare tune (3.2331550674,2.8132163504). No median or expected-paper tune window is used. Slice profiles use the same accepted minima in 0.25 m initial-s bins.

This is a custom single-frequency Fourier maximization, sharing the leading-frequency principle of Laskar's NAFF method. It does not call `nafflib` or perform iterative harmonic subtraction. The earlier DBA analysis used `nafflib.tune` with a second-order Hann window; these PRAB results use the custom estimator described above. No equivalence of the two implementations has been established by a paired refit. The NAFF scalar-product maximization and successive harmonic extraction are described in the [CERN NAFF overview](https://indico.cern.ch/event/797108/contributions/3312193/attachments/1801356/2938840/An_update_on_the_NAFF_tool.pdf).

Both RF and no-RF columns are newly refit with this full-run procedure. The previous eight-turn estimates used 64 samples after skipping 16. Their numerical records remain unchanged in `data/rf-production-60kv-20261127/`; the frozen figures appear on pages 8–10. Finite-window extrema can change with fit length and acceptance, especially for rare particles with small action. Including the initial transient is an analysis choice, not evidence that the tunes are stationary.

New scientific evidence is in `data/full10-20261128/`, including the full-run comparison CSV/JSON, six diagnostic records, native timing/input/case copies, slice minima and import provenance. `figures/opalx-rf-full10-{50,70,90}.pdf` match the validated producer PDFs exactly. Gray curves/hulls describe the earlier no-RF trajectories refit over the same full run; they are accepted-point convex hulls, not probability contours. The existing RF eight-turn plots remain `figures/opalx-rf-60kv-{50,70,90}.pdf`.

Zhou's horizontal PIC core values are reported numerically on page 12. Vertical entries are approximate minima of the previously digitized visible-color Fig. 6 hull, relative to 2.813. The paper does not tabulate vertical PIC core values and calls the vertical coordinate z. These visible footprint boundaries differ in extraction from the reported horizontal PIC cores, whose exact statistic is unspecified. Original image resolution is about 0.0026 tune per pixel; the 70-case threshold sensitivity reaches about 0.010 tune. Hull CSV/provenance remain in `data/zhou-fig6-*` (CC BY 4.0).

## Runtime and separate timing figure

Runtime is the native timing.dat mainTimer wall maximum divided by nominal tracked turns, including startup/warmup and diagnostics. RF results are 1200/1192/1185 s per turn versus 1162 s per turn for each no-RF case, using two MPI ranks/two GPUs. Reanalysis does not change these simulation timings. RF and 0.6 MeV rms spread changed together, with two extra RF probes. Both production configurations use STATDUMPFREQ=1000 and STEPINFOFQ=1000.

**The timing histogram is outside the presentation:** `figures/timing/timing-histogram.pdf` is a separate two-page file. Page 1 shows the distribution of reported aggregate Wall max values, with 49 named timers per configuration/case. Zero values are counted in annotations and excluded from the logarithmic axis. Page 2 compares the eight largest reported component values per turn. Timers are inclusive/nested and cannot be added to obtain exclusive fractions. These are aggregate timer values, not per-step or per-turn timing samples.

The standalone parser reads every three-column Wall max/min/avg row directly, including names with just one trailing padding dot. It avoids double-counting the mainTimer Wall tot row. All 294 timer rows are saved in `figures/timing/timing-values.csv`, with source hashes in `timing-provenance.json`. Neither timing page is included in the Beamer source.

## Inputs and reproduction

The tested RF cases retain 0.6 MeV rms energy spread, a Gaussian 1.5 m bunch cut at 4 sigma, energy-dependent zero-current orbit/Twiss matching, MAX_Y_POWER=5, FFT2D5 ORIGINAL with longitudinal self-fields off, 128x128x763 full-ring cells (about 128 over the 12 m bunch), and a 0.02 ns step. The RF prototype uses two hard-edge 0.05 m gaps, 60 kV each, h=1, 2.734856 MHz and zero synchronous phase. These are adopted OPALX choices; a complete Fig. 6 input is unavailable, and a single mesh/step does not establish convergence.

From this directory:

```sh
~/.venv-h6/bin/python scripts/update_short_full10.py
~/.venv-h6/bin/python scripts/plot_timing_dat.py
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=/tmp/pr693-full10-short xxx-short.tex
cp /tmp/pr693-full10-short/xxx-short.pdf xxx-short.pdf
~/.venv-h6/bin/python scripts/catalog_rf_short.py
```

The table generator validates both configurations and the frozen eight-turn sources; it preserves edits to the main TeX source. `scripts/analyze_full10.py` is the unchanged native-analysis producer. Its full HDF5/particle-fit outputs and helper modules remain on LUMI under `/flash/project_465002453/2d5-PRAB-PAPER/analysis/results/rf-full10-20261128/` and `analysis/`. The earlier eight-turn producer is `scripts/analyze_rf_production.py`. Presentation generation uses checked evidence without refitting or tracking.

Active assets/scripts are covered by `data/rf-production-60kv-20261127/checksums.sha256`, relative to this directory. QA is in `data/short-presentation-qa.json`. Legacy checksums/generators describe previous deck states. Repository-wide pre-existing catalog errors are recorded separately from the presentation's scoped validation.
