# CSNS-FFA comparison proposal — 2026-12-04

Goal: read the OPALX arXiv paper and propose missing CSNS-FFA cross-code evidence. Read-only research; no simulations, source changes, commits or pushes requested.

Sources checked: official arXiv HTML https://arxiv.org/html/2611.00124v1 (29 October 2026); Zhou et al., PRAB 29, 113301, https://doi.org/10.1103/q1xb-z29j; local prior longitudinal analysis in prs/693/longitudinal-model-comparison-20261203; current local OPALX LineDensity.cpp/FFT2D5Algorithm.cpp and public reference FFAG_SC_new.py.

Findings: arXiv has FFT2D5 description (III.6.2) but no CSNS mention or integrated FFA collective benchmark. Existing independent-code comparisons cover TraceWin/G4Beamline. Its multi-GPU beamline scaling has space charge disabled. Local opalx-paper main.tex has different text from arXiv; proposal refers to the published version.

Proposed priority: (1) matched zero-current optics/nonlinear tracking; (2) frozen identical particle snapshot field/kick comparison with PyFFA; (3) matched transverse space-charge tune footprints for 50/70/90 pi mm mrad; (4) RF plus matched longitudinal model and longitudinal moments. Exact raw initial particles/production settings from Zhou remain needed for a definitive replication; digitized hulls provide qualitative evidence only. Compare equal NAFF windows/core definitions, endpoints and robust quantiles, envelopes/emittances, dt/grid/N convergence. Do not extrapolate short-window tunes as a substitute for longer-record convergence.

Physics distinction: baseline PIPEMODE=NONE disables longitudinal self-fields. Existing OPALX g-factor derivative closure is not Zhou/PyFFA finite-disk model. Source check confirms g=6.36, gamma^-2 gather, reference PyFFA disk default radius .04m. Exact Fig6 longitudinal switch still unverified. Need radius/frame/periodic/source quadrature agreement before asserting matched RF+LSC comparison. Also test sensitivity to fixed reference path versus PyFFA energy-dependent reconstructed frame; discrepancy alone does not prove missing OPALX capability.

Recommended paper content: parameter/model table; zero-current optics panel; three matched tune footprints with quantitative endpoint/quantile table; convergence and longitudinal evolution panel; optional equal-accuracy single-GPU end-to-end timing. No new tracking or tests executed for this research task. Recent PR705 ten-turn validation and matched short scaling reports provide existing evidence, not an independent PyFFA validation.
