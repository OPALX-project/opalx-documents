"""Station-based occupancy estimate for ideal half-ring slabs; no GPU occupancy claim."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import h5py
R=Path(__file__).resolve().parent;O=R/'analysis/results/two-gpu-scaling';O.mkdir(exist_ok=True)
request=json.loads((R/'baseline-request.json').read_text());rows=[];timelines=[]
for job in request['production']:
 e=job['emittance'];F=R/('emittance-%s/outputs/prod-%s'%(e,job['job']));case=json.loads((F/'case.json').read_text());events={};first={}
 for station in [0,4]:
  ids=[];times=[]
  with h5py.File(F/('station-%s.h5'%station),'r')as f:
   for g in f.values():ids.append(g['id'][:]);times.append(g['time'][:])
  ids=np.concatenate(ids).astype(int);times=np.concatenate(times);t=np.full(131072,np.inf);np.minimum.at(t,ids,times);assert np.isfinite(t).all();first[station]=t;events[station]=np.sort(times)
 initial=int((first[4]<first[0]).sum());steps=np.arange(case['max_steps']+1);t=steps*case['dt_s'];n0=initial+np.searchsorted(events[0],t,side='right')-np.searchsorted(events[4],t,side='right');assert np.all((n0>=0)&(n0<=131072));f=n0/131072;dominant=np.maximum(f,1-f);trim=t>case['reference_period_s'];row=dict(emittance=e,minimum_side0_fraction=float(f.min()),maximum_side0_fraction=float(f.max()),fraction_time_at_least95percent_on_one_side=float((dominant[trim]>=.95).mean()),fraction_time_at_least99percent_on_one_side=float((dominant[trim]>=.99).mean()),mean_side0_fraction=float(f[trim].mean()),definition='Estimate from station0/4 crossing times, treating these planes as ideal half-ring slab boundaries. Actual odd-grid boundary and closest-path projection differ; not measured per-rank particle counts or hardware wave occupancy. First nominal turn excluded only from this load estimate; NAFF uses all records.')
 rows.append(row);idx=np.arange(0,len(t),100);timelines.append(pd.DataFrame(dict(emittance=e,time_s=t[idx],side0_fraction=f[idx])))
pd.DataFrame(rows).to_csv(O/'slab-occupancy-estimate.csv',index=False);pd.concat(timelines).to_csv(O/'slab-occupancy-estimate-timeline.csv',index=False);print(json.dumps(rows),flush=True)
