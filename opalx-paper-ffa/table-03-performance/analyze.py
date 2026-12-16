#!/usr/bin/env python3
"""Reproducible CSNS-FFA study deliverable; generated results remain local."""
from pathlib import Path
import argparse, hashlib, json, math, os, re, sys
os.environ.setdefault('MPLCONFIGDIR','/tmp/opalx-paper-ffa-mpl')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=Path(__file__).resolve().parent
ROOT=D.parent
COMMON=ROOT/'common'
sys.path.insert(0,str(COMMON/'python'))
plt.rcParams.update({'font.size':10,'axes.labelsize':11,'pdf.fonttype':42,'ps.fonttype':42,'savefig.bbox':'tight'})
def dump(path,value):
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(fig,name):
    fig.savefig(D/(name+'.pdf'));fig.savefig(D/(name+'.png'),dpi=300);plt.close(fig)
def check_run(run,expected_steps):
    import h5py
    if not (run/'COMPLETED').exists():raise RuntimeError(f'Run incomplete: {run}')
    with h5py.File(run/'benchmark.h5','r') as f:
        g=f[max(f,key=lambda n:int(n.split('#')[-1]))]
        ids=g['id'][:].astype(int)
        assert len(ids)==len(np.unique(ids))==131072,run
        assert np.array_equal(np.sort(ids),np.arange(131072)),run
        for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all(),(run,key)
        steps=int(np.ravel(g.attrs['GlobalTrackStep'])[0]);assert steps==expected_steps,(run,steps)
        t=float(np.ravel(g.attrs['TIME'])[0])
    case=json.loads((run/'case.json').read_text())
    assert abs(t-steps*case['dt_s'])<2e-15,(run,t)
    return {'particles':len(ids),'steps':steps,'time_s':t,'input_sha256':sha(run/'benchmark.in')}
def read_stat(run):
    text=(run/'benchmark.stat').read_text()
    names=re.findall(r'&column\s+name=([^,]+),',text)
    rows=[]
    for line in text.splitlines():
        try:r=[float(x) for x in line.split()]
        except ValueError:continue
        if len(r)==len(names):rows.append(r)
    df=pd.DataFrame(rows,columns=names)
    units={}
    for name,decl in re.findall(r'&column\s+name=([^,]+),(.*?)&end',text,re.S):
        m=re.search(r'\bunits\s*=\s*([^,\n]+)',decl)
        if m:units[name]=m.group(1).strip().strip(chr(34))
    df.attrs['units']=units
    assert len(df)>=1 and np.isfinite(df.to_numpy()).all()
    assert (df.numParticles==131072).all()
    return df

# Record the exact analysis revision used by each preparation/analysis process.
import time as _time
provenance=D/'provenance';provenance.mkdir(exist_ok=True)
dump(provenance/f"analysis-{os.environ.get('SLURM_JOB_ID','manual')}-{_time.time_ns()}.json",{
    'argv':sys.argv,'analysis_sha256':sha(Path(__file__)),
    'common_manifest_sha256':sha(COMMON/'manifest.json'),'python':sys.version})

source=COMMON/'historical-performance'
elapsed=pd.read_csv(source/'elapsed-summary.csv');stages=pd.read_csv(source/'max-rank-stage-summary.csv')
elapsed.to_csv(D/'elapsed-summary.csv',index=False);stages.to_csv(D/'max-rank-stage-summary.csv',index=False)
for name in ['sampled-per-rank.csv','sampled-max-rank.csv']:
    pd.read_csv(source/name).to_csv(D/name,index=False)
dump(D/'status.json',{'status':'REANALYZED_EXISTING_MATCHED_EXPERIMENT','job':24252754,
 'limitation':'One trial/rank count, IPC disabled; diagnostics have fences; no PyFFA timing or long-turn scaling claim.',
 'elapsed_ratio_two_over_one':float(elapsed.loc[elapsed.name=='elapsed-np2','main_wall_s'].iloc[0]/elapsed.loc[elapsed.name=='elapsed-np1','main_wall_s'].iloc[0]),'source_report':str(source/'README.md')})
print(elapsed.to_string(index=False));print(stages.to_string(index=False))

base=elapsed[elapsed.name.str.startswith('elapsed-np')][['ranks','steps','main_wall_s','external_srun_wall_s']]
steady=stages[stages.region=='all_steady'].pivot(index='ranks',columns='stage',values='mean_ms')
assert len(steady)==2
base.merge(steady,on='ranks',validate='one_to_one').to_csv(D/'performance.csv',index=False)
