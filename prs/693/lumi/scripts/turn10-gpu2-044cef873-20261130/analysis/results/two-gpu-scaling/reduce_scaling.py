"""Compare native rank maxima without summing nested timer groups."""
from pathlib import Path
import importlib.util,re,json
import pandas as pd
R=Path(__file__).resolve().parent;D=R/'scaling-evidence';spec=importlib.util.spec_from_file_location('native_timing',R.parent/'prab-full-production-20261130/evidence/postprocess-helpers/read_timing.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=[];counts=[]
for e in [50,70,90]:
 for build,n in [('gpu1',1),('gpu2',2)]:
  F=D/('%s-emittance-%d'%(build,e));q=m.read_run_timing(F);assert q['ranks']==n
  # The legacy helper misses names followed by only one padding dot.
  # Parse the complete native wall max/min/avg table for cost ranking.
  for line in(F/'timing.dat').read_text().splitlines():
   hit=re.match(r'^(.*?)\.+\s+(\d+)\s+(.+)$',line.strip())
   if hit:
    values=[float(v)for v in hit[3].split()]
    if len(values)==3:q['timers'][hit[1].strip()]=dict(ranks=int(hit[2]),wall_max_s=values[0],wall_min_s=values[1],wall_avg_s=values[2])
  for name,v in q['timers'].items():rows.append(dict(emittance=e,build=build,timer=name,**v,s_per_turn=v['wall_max_s']/q['nominal_turns']))
  for match in re.finditer(r'Timings(?:\{(\d+)\})?>\s+(.*?)\.+\s+n=\s*(\d+)\s+mean=\s*([\d.eE+-]+)',(F/'run.log').read_text()):
   counts.append(dict(emittance=e,build=build,rank=int(match[1] or 0),timer=match[2].strip(),calls=int(match[3]),mean_s=float(match[4])))
raw=pd.DataFrame(rows);raw.to_csv(R/'native-timers.csv',index=False);pd.DataFrame(counts).to_csv(R/'native-timer-call-counts.csv',index=False)
wide=raw.pivot(index=['emittance','timer'],columns='build',values='s_per_turn').reset_index();wide['change_s_per_turn']=wide.gpu2-wide.gpu1;wide['ratio']=wide.gpu2/wide.gpu1;wide.to_csv(R/'timer-comparison.csv',index=False)
select=['mainTimer','2D5 Solve','2D5 Geometry','2D5 Migration','2D5 Rho Halo','2D5 E Halo','2D5 Poisson','2D5 FFT Rho','2D5 FFT Back','External field eval','TIntegration2','computeMoments','2D5 Plan']
print(wide.loc[wide.timer.isin(select)].to_string(index=False))
print('Binding:')
for e in [50,70,90]:
 s=(D/('gpu2-emittance-%d'%e)/'slurm-job.txt').read_text();print(e,[(k,re.search(r'\b'+k+r'=([^\s]+)',s)[1])for k in ['NodeList','NumCPUs','NumTasks','TresPerNode','TresPerTask']if re.search(r'\b'+k+r'=([^\s]+)',s)])
