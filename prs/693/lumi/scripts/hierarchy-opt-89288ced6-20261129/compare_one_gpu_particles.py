#!/usr/bin/env python3
"""Compare physical input rows across rank-dependent IDs; no new tolerances."""
from pathlib import Path
import hashlib
import json
import h5py
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'analysis/results/one-gpu-50-24140990'
old = ROOT / 'emittance-50/outputs/smok-24139066'
new = ROOT / 'emittance-50/outputs/smok-24140990'
assert json.loads((OUT/'one-gpu-validation.json').read_text())['status'] == 'PASS'
assert (old/'benchmark.in').read_bytes() == (new/'benchmark.in').read_bytes()

def read(path, ranks):
    with h5py.File(path, 'r') as f:
        g = f[max(f, key=lambda key:int(key.split('#')[-1]))]
        ids = g['id'][:]
        assert len(ids) == len(np.unique(ids)) == 131072
        assert np.array_equal(np.sort(ids),np.arange(131072))
        # FROMFILE reads contiguous rank blocks; IPPL IDs are rank + ranks*k.
        # Equal blocks follow from the complete contiguous ID set above.
        # A raw ID therefore identifies different input rows at 1 vs 2 ranks.
        rows = ids // ranks + (ids % ranks) * (131072 // ranks)
        order = np.argsort(rows)
        assert np.array_equal(rows[order],np.arange(131072))
        data = {key:np.asarray(g[key][:],dtype=float)[order]
                for key in ['x','y','z','px','py','pz']}
        assert all(np.isfinite(v).all() for v in data.values())
        return rows[order],data,float(np.ravel(g.attrs['TIME'])[0])

ids,a,t = read(old/'benchmark.h5',2)
newids,b,newt = read(new/'benchmark.h5',1)
assert np.array_equal(ids,newids) and t == newt
rows = []
for key in a:
    delta = b[key]-a[key]
    scale = float(np.std(a[key]))
    rms = float(np.sqrt(np.mean(delta*delta)))
    rows.append(dict(coordinate=key,reference_std=float(np.std(a[key])),
        one_gpu_std=float(np.std(b[key])),
        std_relative_change=float(np.std(b[key])/scale-1) if scale else None,
        centroid_delta_native_units=float(np.mean(b[key])-np.mean(a[key])),
        rms_particle_delta_native_units=rms,
        rms_particle_delta_over_reference_std=rms/scale if scale else None,
        max_abs_particle_delta_native_units=float(np.max(np.abs(delta)))))
pd.DataFrame(rows).to_csv(OUT/'matched-particle-comparison.csv',index=False)
report = dict(matched_particles=len(ids), final_time_s=t,
    particle_matching='Original input row = ID//ranks + (ID%ranks)*(131072//ranks); equal FROMFILE blocks, IPPL rank-strided IDs.',
    reference_job=24139066,one_gpu_job=24140990,rows=rows,
    scope='Quantitative cross-rank differences; no new acceptance threshold. Native HDF5 units.',
    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(OUT/'matched-particle-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
