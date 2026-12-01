#!/usr/bin/env python3
"""Reproduce local NAFF sign/length checks and mean-removal extreme-trace control."""
from pathlib import Path
import argparse,sys,json
import numpy as np
import pandas as pd
import nafflib

R=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--helpers',type=Path,required=True,help='Audited directory containing tune_analysis.py,reference.py,reproduce.py')
    parser.add_argument('--data',type=Path,default=R/'data/naff-full10-20261128')
    parser.add_argument('--output',type=Path,default=R/'data/naff-full10-20261128/local-old-extreme-naff-check.csv')
    args=parser.parse_args();sys.path.insert(0,str(args.helpers))
    from tune_analysis import reference_functions,signals,frequency
    for n in [79,80,81]:
        for q in [2.28,2.71,3.23]:
            z=.002+.003j+np.exp(-2j*np.pi*q*np.arange(n)/8+.4j);z-=z.mean()
            assert abs(-8*float(nafflib.tune(z,window_order=2,window_type='hann'))-q)<1e-5
    functions,p0,_=reference_functions();rows=[]
    for mode in ['rf','no-rf']:
        for e in [50,70,90]:
            with np.load(args.data/mode/('emittance-%s'%e)/'extreme-traces.npz')as data:
                raw=np.empty(len(data['id']),dtype=[(k,data[k].dtype)for k in data.files])
                for k in data.files:raw[k]=data[k]
            for pid in np.unique(raw['id']):
                block=raw[raw['id']==pid][None,:]
                for axis,z in zip(['x','y'],signals(block,functions,p0)):
                    centered=z[0]-z[0].mean()
                    q=-8*float(nafflib.tune(centered,window_order=2,window_type='hann'))
                    uncentered=-8*float(nafflib.tune(z[0],window_order=2,window_type='hann'))
                    rows.append(dict(mode=mode,emittance=e,id=int(pid),axis=axis,custom_Q=float(frequency(z)[0][0]),
                        naff_Q=q,naff_without_mean_removal_Q=uncentered,mean_removal_difference=q-uncentered))
    frame=pd.DataFrame(rows);assert len(frame)==24
    assert abs(frame.mean_removal_difference).max()<1.1e-8
    args.output.parent.mkdir(parents=True,exist_ok=True);frame.to_csv(args.output,index=False)
    print(json.dumps(dict(status='PASS',synthetic_cases=9,extreme_plane_traces=24,
        max_mean_removal_difference=float(abs(frame.mean_removal_difference).max()))))


if __name__=='__main__':main()
