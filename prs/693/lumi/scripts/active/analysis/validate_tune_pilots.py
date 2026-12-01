#!/usr/bin/env python3
"""Validate all-particle public PROBE output before long tune jobs."""
from read_timing import read_run_timing
import json
from pathlib import Path
import re
import sys
import h5py
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree


def bulk(path):
    with h5py.File(str(path),'r') as f:
        names=sorted(f.keys(),key=lambda k:int(k.split('#')[-1]))
        group=f[names[-1]]
        return pd.DataFrame({k:group[k][:] for k in ('id','x','y','z','px','py','pz')})


def hits(path):
    arrays=[]
    with h5py.File(str(path),'r') as f:
        for group in f.values():
            arrays.append(pd.DataFrame({k:group[k][:] for k in ('id','time','x','y','z','px','py','pz')}))
    return pd.concat(arrays,ignore_index=True)


def statistics(path):
    text=path.read_text()
    columns=re.findall(r'&column\s+name=([^,]+),',text)
    rows=[]
    for line in text.splitlines():
        try: values=list(map(float,line.split()))
        except ValueError: continue
        if len(values)==len(columns): rows.append(values)
    return pd.DataFrame(rows,columns=columns)


def validate(root):
    runs=[root/'runs'/name for name in ('pilot-1','pilot-2','pilot-off')]
    reports=[]
    for run in runs:
        timing=read_run_timing(run)
        stats=statistics(run/'benchmark.stat')
        assert len(stats)>=32 and np.isfinite(stats.to_numpy()).all()
        assert (stats.numParticles==131072).all()
        state=bulk(run/'benchmark.h5')
        assert len(state)==131072 and state.id.nunique()==131072
        assert np.isfinite(state.to_numpy()).all()
        crossing=hits(run/'station-0.h5')
        assert len(crossing)>1000 and np.isfinite(crossing.to_numpy()).all()
        assert crossing.time.min()>=0 and crossing.time.max()<=32*2e-11+1e-20
        assert np.max(abs(crossing.z))<1e-10
        reports.append(dict(run=run.name,particles=len(state),probe_hits=len(crossing),
                            final_energy_MeV=float(stats.energy.iloc[-1])))
    a,b=[bulk(run/'benchmark.h5') for run in runs[:2]]
    distance,index=cKDTree(a[['x','y','z']].to_numpy()).query(b[['x','y','z']].to_numpy())
    assert len(np.unique(index))==len(index) and max(distance)<1e-8
    source_row=a.id.to_numpy()[index]
    expected=2*(source_row%65536)+source_row//65536
    assert np.array_equal(expected,b.id.to_numpy())
    mapping=dict(zip(b.id,a.id.to_numpy()[index]))
    crossing=[hits(run/'station-0.h5') for run in runs[:2]]
    crossing[1]['id']=crossing[1].id.map(mapping)
    crossing=[v.sort_values(['id','time']).reset_index(drop=True) for v in crossing]
    assert np.array_equal(crossing[0].id,crossing[1].id)
    difference={k:float(np.max(abs(crossing[0][k]-crossing[1][k]))) for k in crossing[0] if k!='id'}
    assert max(difference[k] for k in ('x','y','z'))<1e-8
    assert max(difference[k] for k in ('px','py','pz'))<1e-9
    sc=bulk(runs[1]/'benchmark.h5').sort_values('id').reset_index(drop=True)
    off=bulk(runs[2]/'benchmark.h5').sort_values('id').reset_index(drop=True)
    assert np.array_equal(sc.id,off.id)
    source_difference=np.linalg.norm(sc[['x','y','z']].to_numpy()-off[['x','y','z']].to_numpy(),axis=1)
    assert np.max(source_difference)<1e-3
    assert abs(reports[2]['final_energy_MeV']-300)<1e-6
    result=dict(passed=True,runs=reports,max_crossing_difference=difference,
                maximum_bulk_position_distance=float(max(distance)),
                paired_source_position_max_difference=float(max(source_difference)),
                id_mapping='validated two-rank interleaving of source rows')
    (root/'PILOT_VALIDATED.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__': validate(Path(sys.argv[1]).resolve())
