"""Write concise full100/prefix10/previous10 scientific comparison from verified evidence."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
L=Path(__file__).resolve().parent;E=L/'evidence/results';A=L/'evidence/audits'
q=json.loads((E/'comparison-summary.json').read_text());assert q['fit_status']=='PASS'
f=pd.DataFrame(q['comparison']);f['job']=f.job.map(lambda v:v['job']if isinstance(v,dict)else v)
f.to_csv(L/'tune-and-runtime-comparison.csv',index=False)
a=pd.read_csv(A/'acceptance-audit.csv');a.to_csv(L/'acceptance-audit.csv',index=False)
by=pd.read_csv(A/'acceptance-by-record-count.csv');by.to_csv(L/'acceptance-by-record-count.csv',index=False)
disp=pd.read_csv(A/'extreme-disposition.csv');disp.to_csv(L/'extreme-disposition.csv',index=False)
rows=[];rf=[];controls=[]
for d in q['diagnostics']:
 e=d['emittance'];v=d['longitudinal'];rf.append(dict(emittance=e,status=v['status'],sigma_s_m=v.get('moments',{}).get('sigma_s_m'),sigma_E_MeV=v.get('moments',{}).get('sigma_E_MeV'),gap0_kV=v.get('rf_gaps',[{},{}])[0].get('voltage_kV'),gap1_kV=v.get('rf_gaps',[{},{}])[1].get('voltage_kV')))
 for axis in ['x','y']:
  full=a[(a.emittance==e)&a.axis.eq(axis)&a.window.eq('full100')].iloc[0];prefix=a[(a.emittance==e)&a.axis.eq(axis)&a.window.eq('first10')].iloc[0];previous=a[(a.emittance==e)&a.axis.eq(axis)&a.window.eq('previous10')].iloc[0]
  assert full.accepted+full.nonfinite+full.edge+full.coherence+full.phase==131072
  rows.append(dict(emittance=e,axis=axis,accepted_full=int(full.accepted),accepted_percent=100*full.accepted/131072,accepted_core=int(full.core_accepted),core_total=int(full.core_particles),nonfinite=int(full.nonfinite),nonfinite_core=int(full.core_nonfinite),edge=int(full.edge),coherence=int(full.coherence),phase=int(full.phase),accepted_prefix=int(prefix.accepted),accepted_previous=int(previous.accepted)))
  p=next(v for v in d['first10_vs_previous']if v['axis']==axis)
  controls.append(dict(emittance=e,previous_delta_Q=float(previous.delta_Q),prefix_delta_Q=float(prefix.delta_Q),extreme_change=float(prefix.delta_Q-previous.delta_Q),**p))
acc=pd.DataFrame(rows);acc.to_csv(L/'acceptance-summary.csv',index=False);r=pd.DataFrame(rf);r.to_csv(L/'rf-longitudinal-turn99.csv',index=False);c=pd.DataFrame(controls);c.to_csv(L/'first10-control.csv',index=False)
def table(df,columns,labels,formats=None):
 formats=formats or {};lines=['| '+' | '.join(labels)+' |','|'+'|'.join(['---']*len(columns))+'|']
 for _,row in df.iterrows():
  cells=[]
  for col in columns:
   v=row[col];cells.append(formats[col].format(v)if col in formats else str(int(v))if isinstance(v,(int,np.integer))else str(v))
  lines.append('| '+' | '.join(cells)+' |')
 return '\n'.join(lines)
tunes=table(f,['emittance','paper_delta_Qx','previous10_delta_Qx','full100_delta_Qx','paper_delta_Qy_visible_hull_approx','previous10_delta_Qy','full100_delta_Qy','wall_s_per_turn'],['Emittance','Zhou ΔQx','10-turn ΔQx','100-turn ΔQx','Zhou ΔQy approx.','10-turn ΔQy','100-turn ΔQy','100-turn s/turn'],{k:'{:.6f}'for k in ['paper_delta_Qx','previous10_delta_Qx','full100_delta_Qx','paper_delta_Qy_visible_hull_approx','previous10_delta_Qy','full100_delta_Qy']}|{'wall_s_per_turn':'{:.1f}'})
accept=table(acc,['emittance','axis','accepted_full','accepted_core','nonfinite','nonfinite_core','coherence','phase'],['Emittance','Axis','Accepted /131072','Accepted core /10441','Nonfinite','Nonfinite core','Coherence reject','Phase reject'])
long=table(r,['emittance','status','sigma_s_m','sigma_E_MeV','gap0_kV','gap1_kV'],['Emittance','Turn99 status','σs [m]','σE [MeV]','Gap0 [kV]','Gap1 [kV]'],{k:'{:.5f}'for k in ['sigma_s_m','sigma_E_MeV','gap0_kV','gap1_kV']})
job=json.loads((L/'jobs.json').read_text());max_ext=float(c.extreme_change.abs().max());max_p95=float(c.p95_abs.max());max_individual=float(c.max_abs.max())
lines=['# Full 100-turn DBA/Laskar NAFF comparison','',f"All three full-window fits completed in analysis job **{q['analysis_job']}**; overall status **{q['status']}**, physics diagnostics **{q['physics_status']}**. Every run retains131072 particles and reaches1828250 steps. Full available records contain799–801 ordered station crossings per particle, with no initial discard, padding or truncation. A separate time-matched first10turn prefix controls the analysis against the previous10turn production.",'',tunes,'',
'The negative maximum depression is `min(accepted Q) − Q0` within `|initial s| <0.15 m`, with Q0=(3.2331550674403444,2.813216350386136). It is not a median. Zhou horizontal values are the existing paper PIC core comparison; vertical values are an approximate digitized visible hull, not explicitly reported numerical maxima. The100turn and10turn runs use the same older044cef873 executable and physical inputs; these data precede the later Enge-workspace/frame optimisations. Differences here are window/beam evolution and acceptance effects, not a solver speedup.',
'','## Acceptance and reliability','',accept,'',
'The100turn window has substantially lower spectral acceptance than10turn. Nonfinite NAFF outputs are excluded by the unchanged validity mask. Other rejected finite estimates fail the unchanged edge, coherence or phase-winding checks. Counts are exclusive in the order nonfinite→edge→coherence→phase. A few edge rejects are included in acceptance-audit.csv. Every axis accounts for all131072 particles and all10441 initial-core particles; no missing record is silently dropped.',
'',f'The time-matched first10prefix has identical accepted counts to the previous10turn results. Maximum change of the reported extrema is {max_ext:.3e}; common-particle frequency differences have p95 at most {max_p95:.3e}, while the largest individual difference is {max_individual:.3e}. These are different statistics: the extrema agreement must not be stated as a bound on every particle. Details: first10-control.csv and acceptance-by-record-count.csv.',
'','The full-window longitudinal-slice curves are plotted against INITIAL s. Longitudinal motion over100turns mixes that label; a flatter curve is a window effect and does not establish improved solver physics. Maximum depression is sample/quality-cut sensitive. extreme-disposition.csv compares the windows on common accepted core IDs and records whether each window\'s winner remains valid in the others.',
'','## Why NAFF can return NaN','',
'The frozen DBA nafflib2.1.1 implementation explicitly returns NaN when its Newton search finds no derivative bracket in the prescribed10 macrosteps. Its initial FFT guess uses floor-power-of-two512 for799–801 samples; Newton refinement and all acceptance diagnostics still use the full input record. We retain this library behaviour rather than pad data, change the search or loosen cuts.',
'','A targeted audit replayed144 saved nonfinite particle-axis signals from the biased first512N801 calibration sample. All saved signals were finite, serial and worker outputs were identically NaN, and the exact frozen Newton body found zero derivative brackets in every case. This is a frequency-search failure, not a nonfinite orbit or MPI discrepancy. Do not extrapolate that calibration sample to the full population; the table above gives actual full counts. Frozen source hashes and per-signal audit results are in audit_nan_return.py, nan-audit/, calibration-evidence/ and the verified analysis evidence.',
'','The extraction method, window, normalised complex signals, arithmetic mean removal, signed Q=−8f and validity formula were unchanged. Only100turn duration/count validation, one-rank source-row mapping, and serial-check diagnostics were adapted. The previous diagnostic asserted NaN==NaN and therefore failed despite identical outputs; it now accepts exact finite equality or two NaNs, while every NaN remains rejected for tune extrema. Unexpected library exceptions and finite serial/worker mismatches still fail. Source and helper hashes, synthetic controls and exact serial-check signals are recorded.',
'','## Longitudinal/RF and runtime','',long,'',
'Both RF gaps are checked on reference cycle98 and common-station longitudinal phase space on turn99, using the existing engineering tolerances unchanged. These checks complement complete particle retention and finite final coordinates. Native runtime/turn comes from timing.dat mainTimer divided by100.0000233697 nominal turns; startup and diagnostics are included. The timing comparison uses different allocations and does not establish a statistically controlled10-vs100 performance trend.',
'','## Provenance and reproduction','',
f"LUMI workspace: `{job['workspace']}`. Analysis is CPU-only with six workers. The CPU partition rejected this account's submission policy, so the established small-g route reserved one GPU; no GPU computation or tracking was launched by the analysis. Analysis wall time: {q['analysis_wall_s']:.1f}s. Production binary SHA256 `{q['binary_sha256']}`; source fingerprint `{q['source_fingerprint']}`. Frozen DBA library and helper hashes appear in evidence/results/comparison-summary.json.",
'','Initial workflow failures are retained: launcher placeholder collision beforePython, an over-strict calibration all-finite assertion, and the serial NaN-equality assertion. Their corrections affected workflow/diagnostics only, with exact signals replayed before the final submission. No simulation/source/input changes or new Git commits/pushes were made.',
'','The compact archive is SHA-verified, as are all included files against the producer manifest. Large station trajectories and particle fit tables remain on LUMI with SHA references. Run the staged analysis.sbatch in a fresh workspace with the same frozen helpers to reproduce fits; run locally with the OPALX Python environment to regenerate this report:',
'','```bash','cd /Users/adelmann/git/opalx','~/.venv-h6/bin/python output/prab-100turn-naff-20261201/write_report.py','```','',
'## Footprints','']
for e in [50,70,90]:lines += [f'![{e} pi mm mrad full100 NAFF](evidence/results/naff100-footprint-{e}.png)','']
text='\n'.join(lines)+'\n'
for before,after in [
 ('retains131072','retains 131,072'),('reaches1828250','reaches 1,828,250'),
 ('contain799','contain 799'),('first10turn prefix','first ten turns'),
 ('first10prefix','first ten-turn prefix'),('100turn','100-turn'),('10turn','10-turn'),
 ('older044','older 044'),('all131072','all 131,072'),('all10441','all 10,441'),
 ('nafflib2.1.1','nafflib 2.1.1'),('prescribed10','prescribed ten'),
 ('floor-power-of-two512','a 512-point FFT'),('for799','for 799'),
 ('replayed144','replayed 144'),('first512N801','first 512 particles with 801 samples'),
 ('Only100','Only 100'),('cycle98','cycle 98'),('turn99','turn 99'),
 ('by100.000','by 100.000'),('beforePython','before Python'),('956.2s','956.2 s')]:text=text.replace(before,after)
text=text.replace('Counts are exclusive in the order',
 'Acceptance requires finite Q, `16/N < Q < 4−16/N`, coherence >0.35 using the retained sin⁴ acceptance window, and `|Q−Q_phase| <0.05`. Counts are exclusive in the order')
(L/'README.md').write_text(text)
print(tunes);print(accept);print(long)
