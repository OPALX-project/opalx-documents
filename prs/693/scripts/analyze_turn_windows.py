#!/usr/bin/env python3
"""Refit recorded PR693 histories; retain the full-window core cohort per axis."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from tune_analysis import load_stations,signals,frequency,reference_functions
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True)
functions,p0,orbit=reference_functions();q0=orbit['tunes'];rows=[]
for eps,folder in ((50,root),(70,root/'emittance-70'),(90,root/'emittance-90')):
    saved=pd.read_csv(str(folder/'space-charge-tunes.csv'))
    core=saved[np.abs(saved.s_initial_m)<.15].copy()
    records,counts=load_stations(folder/'runs/space-charge')
    ids,starts,n=np.unique(records['id'],return_index=True,return_counts=True)
    for axis,ref in zip(('x','y'),q0):
        chosen=core[core['valid_'+axis]].copy();selected=np.searchsorted(ids,chosen.id.to_numpy())
        assert np.array_equal(ids[selected],chosen.id.to_numpy())
        assert (n[selected]>=80).all()
        for length,offset,label in ((32,16,'after2_first4'),(48,16,'after2_first6'),(64,16,'after2_full8'),(32,48,'after6_last4')):
            allq=[];allphase=[];allcoherence=[]
            for first in range(0,len(selected),512):
                loc=selected[first:first+512]
                block=records[starts[loc,None]+offset+np.arange(length)]
                sig=signals(block,functions,p0)[0 if axis=='x' else 1]
                q,c,p=frequency(sig);allq.extend(q);allphase.extend(p);allcoherence.extend(c)
            values=np.asarray(allq);phase=np.asarray(allphase);coherence=np.asarray(allcoherence)
            assert np.isfinite(values).all()
            # Check the unchanged estimator against existing saved results.
            if label=='after2_first4': assert np.max(abs(values-chosen['early_Q'+axis].to_numpy()))<1e-7
            if label=='after2_full8': assert np.max(abs(values-chosen['Q'+axis].to_numpy()))<1e-7
            if label=='after6_last4': assert np.max(abs(values-chosen['late_Q'+axis].to_numpy()))<1e-7
            quality=(values>16./length)&(values<4-16./length)&(coherence>.35)&(abs(values-phase)<.05)
            rows.append(dict(emittance_pi_mm_mrad=eps,axis=axis,window=label,discarded_turns=offset/8.,fit_turns=length/8.,end_turns=(offset+length)/8.,cohort_count=len(chosen),median_Q=float(np.median(values)),median_delta_Q=float(np.median(values)-ref),q05_Q=float(np.quantile(values,.05)),q95_Q=float(np.quantile(values,.95)),window_quality_fraction=float(np.mean(quality)),bare_Q=ref))
    del records
    pd.DataFrame(rows).to_csv(str(out/'turn-window-summary.csv'),index=False)
    print('Completed emittance {}'.format(eps),flush=True)
(out/'turn-window-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
