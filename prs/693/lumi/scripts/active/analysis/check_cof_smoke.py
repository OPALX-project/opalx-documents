#!/usr/bin/env python3
"""Validate the six requested COF/smoke runs after Slurm completion."""
from pathlib import Path
import json,re,sys
import numpy as np
import h5py
from read_timing import read_timing
ROOT=Path('/flash/project_465002453/2d5-PRAB-PAPER')
JOBS={50:('24037295','24037269'),70:('24037296','24037272'),90:('24037297','24037274')}
smoke_only='--smoke-only' in sys.argv
rows=[]
for e,(cof,smoke) in JOBS.items():
    case=ROOT/f'emittance-{e}';c=case/'outputs'/f'cof-{cof}';s=case/'outputs'/f'smok-{smoke}'
    q=[None,None];orbit=None
    if not smoke_only:
        assert (c/'COMPLETED').is_file(),str(c)
        orbit=json.loads((c/f'emittance-{e}.json').read_text())
        assert orbit['converged'] and orbit['stability']=='STABLE'
        q=[orbit['full_tunes']['horizontal'],orbit['full_tunes']['vertical']]
        assert max(abs(np.asarray(q)-[3.233155066402774,2.8132163500345055]))<1e-7
        assert max(abs(np.asarray(orbit['residual'])))<1e-10
    assert (s/'COMPLETED').is_file(),str(s)
    metadata=json.loads((s/'case.json').read_text());assert metadata['max_steps']==32
    log=(s/'run.log').read_text();m=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',log)
    assert m and int(m[1])==32
    text=(s/'benchmark.stat').read_text();names=re.findall(r'&column\s+name=([^,]+),',text);data=[]
    for line in text.splitlines():
        try:values=list(map(float,line.split()))
        except ValueError:continue
        if len(values)==len(names):data.append(values)
    data=np.asarray(data);assert len(data)>=32 and np.isfinite(data).all()
    assert (data[:,names.index('numParticles')]==131072).all()
    with h5py.File(str(s/'benchmark.h5'),'r') as f:
        last=sorted(f,key=lambda k:int(k.split('#')[-1]))[-1];g=f[last]
        assert len(g['id'])==131072 and len(np.unique(g['id'][:]))==131072
        for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all()
    hits=0
    with h5py.File(str(s/'station-0.h5'),'r') as f:
        for g in f.values():
            hits+=len(g['id'])
            for key in ['time','x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all()
    assert hits>1000
    timing=read_timing(s/'timing.dat')
    rows.append(dict(emittance=e,cof_job=cof,smoke_job=smoke,cof_converged=None if smoke_only else True,Qx=q[0],Qy=q[1],max_orbit_residual=None if smoke_only else float(max(abs(np.asarray(orbit['residual'])))),smoke_steps=32,particles=131072,finite_bulk_and_probe=True,station0_hits=hits,smoke_opal_wall_s=timing['main_wall_s']))
out=ROOT/('analysis/results/smoke-20261126.json' if smoke_only else 'analysis/results/cof-smoke-20261126.json');out.write_text(json.dumps(dict(status='PASS',runs=rows),indent=2)+'\n');print(out);print(json.dumps(rows,indent=2))
