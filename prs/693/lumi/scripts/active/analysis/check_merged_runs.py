#!/usr/bin/env python3
"""Validate new-PR COF/smoke outputs and compare converged bare tunes to the paper."""
from pathlib import Path
import json,re,sys
import numpy as np
import h5py
from read_timing import read_timing
BASE=Path('/flash/project_465002453/2d5-PRAB-PAPER');ROOT=Path('/flash/project_465002453/opalx-pr693')
request=json.loads((BASE/'analysis/merged-cof-smoke-request.json').read_text());build=request;assert build['source_head']=='6292012cbc90ae1d8a191d55606e347a710df4a3'
smoke_only='--smoke-only' in sys.argv
rows=[]
for e in [50,70,90]:
 result=dict(emittance=e,source_head=build['source_head'],binary_sha256=build['binary_sha256'])
 for mode in (['smok'] if smoke_only else ['cof','smok']):
  job=next(j['job'] for j in request['runs'] if j['emittance']==e and j['mode']==mode)
  run=BASE/f'emittance-{e}'/'outputs'/f'{mode}-{job}';assert (run/'COMPLETED').is_file(),str(run)
  assert (run/'binary.sha256').read_text().split()[0]==build['binary_sha256']
  result[mode+'_job']=job
  assert Path((run/'executable-path.txt').read_text().strip()).resolve()==Path(build['candidate']).resolve()
  if mode=='cof':
   d=json.loads((run/f'emittance-{e}.json').read_text());assert d['converged'] and d['stability']=='STABLE'
   q=np.asarray([d['full_tunes']['horizontal'],d['full_tunes']['vertical']]);paper=np.asarray([3.233,2.813]);old=np.asarray([3.233155067019987,2.8132163501997876])
   assert np.isfinite(q).all();residual=float(max(abs(np.asarray(d['residual']))));assert residual<1e-10
   result.update(Qx=float(q[0]),Qy=float(q[1]),paper_Qx=3.233,paper_Qy=2.813,delta_from_paper=(q-paper).tolist(),delta_from_previous_build=(q-old).tolist(),agrees_with_paper_to_reported_precision=bool(np.all(abs(q-paper)<.0005)),cof_residual=residual,cof_converged=True)
   match=re.search(r'mainTimer\.+\s+n=\s*\d+\s+mean=\s*([-+.0-9eE]+)',(run/'run.log').read_text());result['cof_native_wall_s']=float(match[1]) if match else None
   assert result['cof_native_wall_s'] is not None and result['cof_native_wall_s']<=180
  else:
   log=(run/'run.log').read_text();m=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',log);assert m and int(m[1])==32
   text=(run/'benchmark.stat').read_text();names=re.findall(r'&column\s+name=([^,]+),',text);values=[]
   for line in text.splitlines():
    try:v=list(map(float,line.split()))
    except ValueError:continue
    if len(v)==len(names):values.append(v)
   values=np.asarray(values);assert len(values)>=32 and np.isfinite(values).all();assert (values[:,names.index('numParticles')]==131072).all()
   with h5py.File(str(run/'benchmark.h5'),'r') as f:
    g=f[sorted(f,key=lambda k:int(k.split('#')[-1]))[-1]];assert len(g['id'])==131072 and len(np.unique(g['id'][:]))==131072
    for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all()
   hits=0
   with h5py.File(str(run/'station-0.h5'),'r') as f:
    for g in f.values():
     hits+=len(g['id'])
     for key in ['time','x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all()
   assert hits>1000
   result.update(smoke_steps=32,macroparticles=131072,smoke_probe_hits=hits,smoke_finite=True,smoke_native_wall_s=read_timing(run/'timing.dat')['main_wall_s'])
 rows.append(result)
report=dict(status='PASS',validation_scope='smoke only' if smoke_only else 'COF and smoke',source_head=build['source_head'],binary_sha256=build['binary_sha256'],paper_vertical_axis='Qy here corresponds to Qz in paper',runs=rows)
out=BASE/'analysis/results'/('merged-pr693-'+build['source_head'][:12]+('-smoke.json' if smoke_only else '-cof-smoke.json'));out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
