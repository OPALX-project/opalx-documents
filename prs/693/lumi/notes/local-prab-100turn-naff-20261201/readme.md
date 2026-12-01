# Full 100-turn DBA/Laskar NAFF comparison

All three full-window fits completed in analysis job **24171812**; overall status **PASS**, physics diagnostics **PASS**. Every run retains 131,072 particles and reaches 1,828,250 steps. Full available records contain 799–801 ordered station crossings per particle, with no initial discard, padding or truncation. A separate time-matched first ten turns controls the analysis against the previous10-turn production.

| Emittance | Zhou ΔQx | 10-turn ΔQx | 100-turn ΔQx | Zhou ΔQy approx. | 10-turn ΔQy | 100-turn ΔQy | 100-turn s/turn |
|---|---|---|---|---|---|---|---|
| 50 | -0.491300 | -0.521992 | -0.511589 | -0.533332 | -0.549662 | -0.531693 | 318.1 |
| 70 | -0.350500 | -0.389521 | -0.361504 | -0.383954 | -0.391268 | -0.387164 | 314.6 |
| 90 | -0.263600 | -0.325951 | -0.277523 | -0.300967 | -0.342211 | -0.301573 | 317.4 |

The negative maximum depression is `min(accepted Q) − Q0` within `|initial s| <0.15 m`, with Q0=(3.2331550674403444,2.813216350386136). It is not a median. Zhou horizontal values are the existing paper PIC core comparison; vertical values are an approximate digitized visible hull, not explicitly reported numerical maxima. The100-turn and10-turn runs use the same older 044cef873 executable and physical inputs; these data precede the later Enge-workspace/frame optimisations. Differences here are window/beam evolution and acceptance effects, not a solver speedup.

## Acceptance and reliability

| Emittance | Axis | Accepted /131072 | Accepted core /10441 | Nonfinite | Nonfinite core | Coherence reject | Phase reject |
|---|---|---|---|---|---|---|---|
| 50 | x | 70065 | 8274 | 13886 | 570 | 10458 | 36662 |
| 50 | y | 64097 | 8200 | 13956 | 599 | 11786 | 41233 |
| 70 | x | 88853 | 9851 | 13078 | 350 | 5017 | 24123 |
| 70 | y | 85934 | 9770 | 13566 | 402 | 5690 | 25882 |
| 90 | x | 102326 | 10015 | 11218 | 216 | 2033 | 15494 |
| 90 | y | 101817 | 10095 | 11579 | 317 | 2391 | 15285 |

The100-turn window has substantially lower spectral acceptance than10-turn. Nonfinite NAFF outputs are excluded by the unchanged validity mask. Other rejected finite estimates fail the unchanged edge, coherence or phase-winding checks. Acceptance requires finite Q, `16/N < Q < 4−16/N`, coherence >0.35 using the retained sin⁴ acceptance window, and `|Q−Q_phase| <0.05`. Counts are exclusive in the order nonfinite→edge→coherence→phase. A few edge rejects are included in acceptance-audit.csv. Every axis accounts for all 131,072 particles and all 10,441 initial-core particles; no missing record is silently dropped.

The time-matched first ten-turn prefix has identical accepted counts to the previous10-turn results. Maximum change of the reported extrema is 2.515e-08; common-particle frequency differences have p95 at most 4.635e-09, while the largest individual difference is 1.659e-06. These are different statistics: the extrema agreement must not be stated as a bound on every particle. Details: first10-control.csv and acceptance-by-record-count.csv.

The full-window longitudinal-slice curves are plotted against INITIAL s. Longitudinal motion over100-turns mixes that label; a flatter curve is a window effect and does not establish improved solver physics. Maximum depression is sample/quality-cut sensitive. extreme-disposition.csv compares the windows on common accepted core IDs and records whether each window's winner remains valid in the others.

## Why NAFF can return NaN

The frozen DBA nafflib 2.1.1 implementation explicitly returns NaN when its Newton search finds no derivative bracket in the prescribed ten macrosteps. Its initial FFT guess uses a 512-point FFT for 799–801 samples; Newton refinement and all acceptance diagnostics still use the full input record. We retain this library behaviour rather than pad data, change the search or loosen cuts.

A targeted audit replayed 144 saved nonfinite particle-axis signals from the biased first 512 particles with 801 samples calibration sample. All saved signals were finite, serial and worker outputs were identically NaN, and the exact frozen Newton body found zero derivative brackets in every case. This is a frequency-search failure, not a nonfinite orbit or MPI discrepancy. Do not extrapolate that calibration sample to the full population; the table above gives actual full counts. Frozen source hashes and per-signal audit results are in audit_nan_return.py, nan-audit/, calibration-evidence/ and the verified analysis evidence.

The extraction method, window, normalised complex signals, arithmetic mean removal, signed Q=−8f and validity formula were unchanged. Only 100-turn duration/count validation, one-rank source-row mapping, and serial-check diagnostics were adapted. The previous diagnostic asserted NaN==NaN and therefore failed despite identical outputs; it now accepts exact finite equality or two NaNs, while every NaN remains rejected for tune extrema. Unexpected library exceptions and finite serial/worker mismatches still fail. Source and helper hashes, synthetic controls and exact serial-check signals are recorded.

## Longitudinal/RF and runtime

| Emittance | Turn99 status | σs [m] | σE [MeV] | Gap0 [kV] | Gap1 [kV] |
|---|---|---|---|---|---|
| 50 | PASS | 1.48170 | 0.61433 | 59.96705 | 59.94068 |
| 70 | PASS | 1.48955 | 0.61221 | 59.97122 | 59.93635 |
| 90 | PASS | 1.49448 | 0.61099 | 60.00238 | 60.01857 |

Both RF gaps are checked on reference cycle 98 and common-station longitudinal phase space on turn 99, using the existing engineering tolerances unchanged. These checks complement complete particle retention and finite final coordinates. Native runtime/turn comes from timing.dat mainTimer divided by 100.0000233697 nominal turns; startup and diagnostics are included. The timing comparison uses different allocations and does not establish a statistically controlled10-vs100 performance trend.

## Provenance and reproduction

LUMI workspace: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/analysis/naff100-20261201`. Analysis is CPU-only with six workers. The CPU partition rejected this account's submission policy, so the established small-g route reserved one GPU; no GPU computation or tracking was launched by the analysis. Analysis wall time: 956.2 s. Production binary SHA256 `127a5171566a519dffd6addbdcd6999e911d981b2a5f7e05967a299234568569`; source fingerprint `5230a6bb062f47363fc9d02cd191a6e0e00a010ee13c37f06b3d1f06eca1c328`. Frozen DBA library and helper hashes appear in evidence/results/comparison-summary.json.

Initial workflow failures are retained: launcher placeholder collision before Python, an over-strict calibration all-finite assertion, and the serial NaN-equality assertion. Their corrections affected workflow/diagnostics only, with exact signals replayed before the final submission. No simulation/source/input changes or new Git commits/pushes were made.

The compact archive is SHA-verified, as are all included files against the producer manifest. Large station trajectories and particle fit tables remain on LUMI with SHA references. Run the staged analysis.sbatch in a fresh workspace with the same frozen helpers to reproduce fits; run locally with the OPALX Python environment to regenerate this report:

```bash
cd /Users/adelmann/git/opalx
~/.venv-h6/bin/python output/prab-100-turn-naff-20261201/write_report.py
```

## Footprints

![50 pi mm mrad full100 NAFF](evidence/results/naff100-footprint-50.png)

![70 pi mm mrad full100 NAFF](evidence/results/naff100-footprint-70.png)

![90 pi mm mrad full100 NAFF](evidence/results/naff100-footprint-90.png)

