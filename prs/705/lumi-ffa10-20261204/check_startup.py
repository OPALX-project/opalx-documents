#!/usr/bin/env python3
from pathlib import Path
import json
import h5py
import numpy as np
R=Path(__file__).resolve().parent
with np.load(R/'input-snapshot/emittance-90-source-labels.npz') as z:
    source_row=np.empty(131072,dtype=int)
    source_row[z['id'].astype(int)]=z['source_row'].astype(int)
arrays={}
checks=[]
for ranks in [1,2]:
    path=R/('smoke-np'+str(ranks))/'smoke.h5'
    with h5py.File(path,'r') as f:
        g=f[max(f,key=lambda n:int(n.split('#')[-1]))]
        assert len(g['id'])==131072
        assert int(np.ravel(g.attrs['GlobalTrackStep'])[0])==10
        assert abs(float(np.ravel(g.attrs['TIME'])[0])-2e-10)<1e-21
        ids=g['id'][:].astype(int)
        assert np.array_equal(np.sort(ids),np.arange(131072))
        rows=ids if ranks==1 else source_row[ids]
        order=np.argsort(rows)
        values=np.array([g[k][:][order] for k in ['x','y','z','px','py','pz']])
        assert np.isfinite(values).all()
        arrays[ranks]=values
        checks.append(dict(ranks=ranks,particles=len(ids),steps=10,physical_time_s=2e-10))
difference=np.max(abs(arrays[1]-arrays[2]),axis=1)
# Compare the same source-file rows, not IDs allocated differently by rank count.
assert np.allclose(arrays[1],arrays[2],rtol=5e-10,atol=5e-11),difference
result=dict(status='PASS',checks=checks,max_abs_difference_by_coordinate=difference.tolist(),
            coordinates=['x','y','z','px','py','pz'],identity='source_row from the immutable distribution labels',
            tolerance='rtol5e-10,atol5e-11: startup rank-consistency check; no tune tolerance is changed')
(R/'startup-validation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
