"""Compare the same first-return populations with TRACK_DT and TRACK_DT/2."""
from pathlib import Path
import json
import numpy as np
import h5py
HERE=Path(__file__).resolve().parent
rows=json.loads((HERE/'analysis.json').read_text())
actions=lambda c:np.array([np.sqrt(np.linalg.det(c[k:k+2,k:k+2])) for k in (0,2)])
out=[]
for j in json.loads((HERE/'tracking-dt-half-results.json').read_text()):
    assert j['exit_code']==0
    base=next(r for r in rows if r['case']==j['case'] and r['mode']==j['mode'] and r['ranks']==1)
    d=Path(j['directory']);mode=j['mode']
    m=json.loads((d/f'{mode}-match.json').read_text());target=np.array(m['covariance'])
    assert np.array_equal(target,np.array(base['target_covariance']))
    with h5py.File(d/f'{mode}-section.h5') as f:
        cols={k:np.concatenate([g[k][:] for g in f.values()]) for k in ('x','y','z','px','py','pz','time','id')}
    mask=(cols['time']>.5*base['cof_duration_s'])&(cols['time']<1.5*base['cof_duration_s'])
    assert mask.sum()==4096 and len(np.unique(cols['id'][mask]))==4096
    a=np.array(m['source']['laboratory_to_section_rotation']);origin=np.array(m['source']['section_origin_m'])
    pos=(np.array([cols[k][mask] for k in ('x','y','z')]).T-origin)@a.T
    mom=np.array([cols[k][mask] for k in ('px','py','pz')]).T@a.T
    c=np.cov(np.column_stack((pos[:,0],mom[:,0],pos[:,1],mom[:,1])),rowvar=False,ddof=0)
    err=np.linalg.norm((c-target)/np.sqrt(np.outer(target.diagonal(),target.diagonal())))/2
    drift=100*(actions(c)/actions(np.array(base['initial_covariance']))-1)
    out.append({'case':j['case'],'mode':mode,'base_dt_s':1e-11,'half_dt_s':5e-12,'base_error':base['first_return_target_error'],'half_dt_error':float(err),'base_max_emittance_drift_percent':base['max_projected_emittance_drift_percent'],'half_dt_max_emittance_drift_percent':float(max(abs(drift))),'half_dt_covariance':c.tolist(),'complete_first_return':True})
(HERE/'tracking-convergence-analysis.json').write_text(json.dumps(out,indent=2)+'\n')
for row in out:print({k:v for k,v in row.items() if k!='half_dt_covariance'})
