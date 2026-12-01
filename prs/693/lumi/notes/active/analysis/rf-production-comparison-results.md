**RF production comparison: Zhou and the previous runs without RF**

All three production runs completed successfully. All diagnostics passed: 131072 particles retained in each case, finite final phase space, consecutive probe sequences, correct physical duration and input/binary hashes. Both RF gaps were checked on reference cycle 8; longitudinal moments were checked with a complete turn-9 cohort.

Signed maximum accepted core shifts are ΔQ=Q−Q0. A more negative value denotes stronger depression. The estimator is unchanged: minimum accepted particle tune within |initial s|<0.15 m, using 64 spatial samples after the first 16 (eight fitted turns after two discarded turns). No median is used.

| Emittance [π mm mrad] | RF ΔQx | Previous no-RF ΔQx | Zhou reported PIC ΔQx |
|---:|---:|---:|---:|
| 50 | -0.5305 | -0.4833 | -0.4913 |
| 70 | -0.4210 | -0.3895 | -0.3505 |
| 90 | -0.3295 | -0.3104 | -0.2636 |

| Emittance [π mm mrad] | RF ΔQy | Previous no-RF ΔQy | Zhou visible-hull ΔQy, approximate |
|---:|---:|---:|---:|
| 50 | -0.5665 | -0.4891 | ≈ -0.533 |
| 70 | -0.4112 | -0.3611 | ≈ -0.384 |
| 90 | -0.3187 | -0.2822 | ≈ -0.301 |

Zhou reports numerical horizontal PIC core tunes 2.7417, 2.8825 and 2.9694 on page 12, with bare tunes (3.233, 2.813). The paper does not tabulate vertical PIC core values. The approximate vertical entries above use the minimum visible Qy of the previously digitized Fig. 6 color hull, minus 2.813. They describe visible footprint boundaries. Their extraction differs from the reported horizontal PIC values, whose precise core statistic is unspecified. The source image has about 0.0026 tune per pixel; threshold sensitivity in the 70 case reaches about 0.010 tune. The hull and its provenance are preserved in source-data/.

Shifts use the existing magnetic-only COF reference: OPALX bare tunes (3.2331550674, 2.8132163504), consistent with the independent periodic-optics calculation.

| Emittance [π mm mrad] | RF Qx at maximum depression | RF Qy at maximum depression |
|---:|---:|---:|
| 50 | 2.702697 | 2.246729 |
| 70 | 2.812195 | 2.401978 |
| 90 | 2.903615 | 2.494524 |

| Emittance [π mm mrad] | RF runtime [s/turn] | Previous no-RF [s/turn] | Observed change |
|---:|---:|---:|---:|
| 50 | 1200 | 1162 | +3.27% |
| 70 | 1192 | 1162 | +2.58% |
| 90 | 1185 | 1162 | +1.98% |

Runtime is the maximum mainTimer wall time in native timing.dat divided by nominal turns. Startup, warmup and diagnostics are included. Each simulation used two MPI ranks and two GPUs. Ten-turn Slurm durations were 3:20:07, 3:18:56 and 3:17:37; native mainTimer totals were 12000, 11920 and 11850 seconds. The previous mainTimer total was 11620 seconds in each case.

The RF-plus-spread maxima have larger magnitudes than the previous maxima in both planes. Increases in |ΔQx| are 9.7%, 8.1% and 6.2%; in |ΔQy| they are 15.8%, 13.9% and 12.9% for 50, 70 and 90, respectively.

These are tail-sensitive sample maxima. The extreme fits come from particles with small action in the measured plane; their coherence and independent phase estimates satisfy the original cuts. Low-tail quantiles and matched accepted-ID cohorts are retained in cohort-and-tail-checks.csv. For example, the 90-case horizontal RF maximum becomes −0.3174 on the common accepted-ID subset, compared with the primary −0.3295 and previous −0.3104. This illustrates the sensitivity to fit acceptance without changing the primary estimator.

Finite energy spread and a fixed ten-reference-turn stop leave some particles with 79 rather than 80 spatial samples. The original fit still requires 80. Of 10441 initial core particles, roughly 8200 have accepted RF fits per plane, versus roughly 10300 in the previous no-RF results. All 131072 particles remain tracked; fit acceptance and particle retention are separate diagnostics.

The new cases add both two 60 kV gaps and 0.6 MeV rms energy spread. They also add two RF probes. This comparison therefore includes all three changes. The binary is identical to that used for the previous results: f8ac635389152f906f0df022978e6a834e671ba0; SHA256 cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c. Original source rows, longitudinal positions and KV actions were preserved, with energy-dependent closed-orbit/Twiss matching for the finite-spread input.

Longitudinal self-fields remain off. The mesh is 128×128×763 over the full ring, approximately 128 cells over the nominal 12 m bunch; the step is 0.02 ns. One grid and step size do not establish numerical convergence.

Production jobs: 50 → 24065128; 70 → 24065129; 90 → 24065130. Analysis job 24088871 completed successfully in 3 min 46 s. Full results, per-particle fits, footprints, slice maxima, longitudinal phase space, diagnostic records, scripts and checksums are in /flash/project_465002453/2d5-PRAB-PAPER/analysis/results/rf-production-60kv-20261127. The same folder is copied beside the local version of this report.

Source: [Kai Zhou et al., Phys. Rev. Accel. Beams 29, 113301 (2026), page 12 and Fig. 6](https://doi.org/10.1103/q1xb-z29j).
