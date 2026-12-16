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

rows=[]
fig,axes=plt.subplots(1,2,figsize=(7,2.7))
source=ROOT/'figure-02-tune-footprints'/'runs'
for e in [50,70,90]:
    for mode,style in [('on','-'),('off','--')]:
        run=source/f'e{e}-rf-{mode}';check_run(run,182825);df=read_stat(run)
        df.to_csv(D/f'moments-e{e}-rf-{mode}.csv',index=False)
        # Native global Cartesian rms sizes are not the longitudinal bunch length in a curved ring.
        # ENERGY/dE are genuine global energy moments; longitudinal length needs path projection.
        time_column=next(k for k in ['t','time'] if k in df.columns)
        time_unit=df.attrs['units'][time_column]
        factor={'s':1e6,'ms':1e3,'us':1.,'ns':1e-3}[time_unit]
        x=df[time_column]*factor
        energy_column=next(k for k in ['energy','ENERGY'] if k in df.columns)
        spread_column=next(k for k in ['dE','denergy'] if k in df.columns)
        axes[0].plot(x,df[energy_column],style,label=f'{e} RF {mode}')
        axes[1].plot(x,df[spread_column],style)
        rows.append({'emittance':e,'rf':mode,'first_recorded_mean_energy_MeV':df[energy_column].iloc[0],
            'final_mean_energy_MeV':df[energy_column].iloc[-1],'first_recorded_rms_energy_spread_MeV':df[spread_column].iloc[0],
            'final_rms_energy_spread_MeV':df[spread_column].iloc[-1]})
axes[0].set(xlabel='Time [us]',ylabel='Mean kinetic energy [MeV]');axes[0].legend(fontsize=6,ncol=2)
axes[1].set(xlabel='Time [us]',ylabel='RMS kinetic-energy spread [MeV]')
save(fig,'longitudinal-energy-moments')
pd.DataFrame(rows).to_csv(D/'longitudinal-summary.csv',index=False)
dump(D/'status.json',{'status':'COMPLETE_RF_BASELINE_ONLY','longitudinal_self_fields':False,
 'missing':'Finite-disk matched RF+LSC tracking, exact Zhou longitudinal ensemble, projected bunch length/phase space.'})
