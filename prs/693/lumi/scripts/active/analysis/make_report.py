"""Generate a readable comparison from the checked CSV and diagnostic records."""
from pathlib import Path
import json
import pandas as pd

b=Path('/flash/project_465002453/2d5-PRAB-PAPER');a=b/'analysis'
out=a/'results/rf-production-60kv-20261127'
r=json.loads((out/'comparison-summary.json').read_text());assert r['status']=='PASS'
df=pd.read_csv(out/'paper-and-previous-comparison.csv').sort_values('emittance_pi_mm_mrad')
lines=['**RF production comparison: Zhou and the previous runs without RF**','',
 'All three production runs completed successfully. All diagnostics passed: 131072 particles retained in each case, finite final phase space, consecutive probe sequences, correct physical duration and input/binary hashes. Both RF gaps were checked on reference cycle 8; longitudinal moments were checked with a complete turn-9 cohort.','',
 'Signed maximum accepted core shifts are ΔQ=Q−Q0. A more negative value denotes stronger depression. The estimator is unchanged: minimum accepted particle tune within |initial s|<0.15 m, using 64 spatial samples after the first 16 (eight fitted turns after two discarded turns). No median is used.','',
 '| Emittance [π mm mrad] | RF ΔQx | Previous no-RF ΔQx | Zhou reported PIC ΔQx |',
 '|---:|---:|---:|---:|']
for _,v in df.iterrows():
 lines.append('| %d | %.4f | %.4f | %.4f |'%(v.emittance_pi_mm_mrad,v.delta_Qx_maximum_depression,v.previous_delta_Qx,v.paper_delta_Qx))
lines+=['','| Emittance [π mm mrad] | RF ΔQy | Previous no-RF ΔQy | Zhou visible-hull ΔQy, approximate |','|---:|---:|---:|---:|']
for _,v in df.iterrows():
 lines.append('| %d | %.4f | %.4f | ≈ %.3f |'%(v.emittance_pi_mm_mrad,v.delta_Qy_maximum_depression,v.previous_delta_Qy,v.paper_delta_Qy_visible_hull_approx))
lines+=['',
 'Zhou reports numerical horizontal PIC core tunes 2.7417, 2.8825 and 2.9694 on page 12, with bare tunes (3.233, 2.813). The paper does not tabulate vertical PIC core values. The approximate vertical entries above use the minimum visible Qy of the previously digitized Fig. 6 color hull, minus 2.813. They describe visible footprint boundaries. Their extraction differs from the reported horizontal PIC values, whose precise core statistic is unspecified. The source image has about 0.0026 tune per pixel; threshold sensitivity in the 70 case reaches about 0.010 tune. The hull and its provenance are preserved in source-data/.','',
 'Shifts use the existing magnetic-only COF reference: OPALX bare tunes (3.2331550674, 2.8132163504), consistent with the independent periodic-optics calculation.','',
 '| Emittance [π mm mrad] | RF Qx at maximum depression | RF Qy at maximum depression |','|---:|---:|---:|']
for _,v in df.iterrows():lines.append('| %d | %.6f | %.6f |'%(v.emittance_pi_mm_mrad,v.Qx_core_min,v.Qy_core_min))
lines+=['','| Emittance [π mm mrad] | RF runtime [s/turn] | Previous no-RF [s/turn] | Observed change |','|---:|---:|---:|---:|']
for _,v in df.iterrows():lines.append('| %d | %.0f | %.0f | +%.2f%% |'%(v.emittance_pi_mm_mrad,v.wall_s_per_turn,v.previous_wall_s_per_turn,v.runtime_change_percent))
lines+=['',
 'Runtime is the maximum mainTimer wall time in native timing.dat divided by nominal turns. Startup, warmup and diagnostics are included. Each simulation used two MPI ranks and two GPUs. Ten-turn Slurm durations were 3:20:07, 3:18:56 and 3:17:37; native mainTimer totals were 12000, 11920 and 11850 seconds. The previous mainTimer total was 11620 seconds in each case.','',
 'The RF-plus-spread maxima have larger magnitudes than the previous maxima in both planes. Increases in |ΔQx| are %.1f%%, %.1f%% and %.1f%%; in |ΔQy| they are %.1f%%, %.1f%% and %.1f%% for 50, 70 and 90, respectively.'%tuple(
  [100*(abs(v.delta_Qx_maximum_depression)/abs(v.previous_delta_Qx)-1)for _,v in df.iterrows()]+
  [100*(abs(v.delta_Qy_maximum_depression)/abs(v.previous_delta_Qy)-1)for _,v in df.iterrows()]),'',
 'These are tail-sensitive sample maxima. The extreme fits come from particles with small action in the measured plane; their coherence and independent phase estimates satisfy the original cuts. Low-tail quantiles and matched accepted-ID cohorts are retained in cohort-and-tail-checks.csv. For example, the 90-case horizontal RF maximum becomes −0.3174 on the common accepted-ID subset, compared with the primary −0.3295 and previous −0.3104. This illustrates the sensitivity to fit acceptance without changing the primary estimator.','',
 'Finite energy spread and a fixed ten-reference-turn stop leave some particles with 79 rather than 80 spatial samples. The original fit still requires 80. Of 10441 initial core particles, roughly 8200 have accepted RF fits per plane, versus roughly 10300 in the previous no-RF results. All 131072 particles remain tracked; fit acceptance and particle retention are separate diagnostics.','',
 'The new cases add both two 60 kV gaps and 0.6 MeV rms energy spread. They also add two RF probes. This comparison therefore includes all three changes. The binary is identical to that used for the previous results: '+r['source_head']+'; SHA256 '+r['binary_sha256']+'. Original source rows, longitudinal positions and KV actions were preserved, with energy-dependent closed-orbit/Twiss matching for the finite-spread input.','',
 'Longitudinal self-fields remain off. The mesh is 128×128×763 over the full ring, approximately 128 cells over the nominal 12 m bunch; the step is 0.02 ns. One grid and step size do not establish numerical convergence.','',
 'Production jobs: 50 → 24065128; 70 → 24065129; 90 → 24065130. Analysis job 24088871 completed successfully in 3 min 46 s. Full results, per-particle fits, footprints, slice maxima, longitudinal phase space, diagnostic records, scripts and checksums are in /flash/project_465002453/2d5-PRAB-PAPER/analysis/results/rf-production-60kv-20261127. The same folder is copied beside the local version of this report.','',
 'Source: [Kai Zhou et al., Phys. Rev. Accel. Beams 29, 113301 (2026), page 12 and Fig. 6](https://doi.org/10.1103/q1xb-z29j).']
p=a/'rf-production-comparison-results.md';p.write_text('\n'.join(lines)+'\n');print(p)
