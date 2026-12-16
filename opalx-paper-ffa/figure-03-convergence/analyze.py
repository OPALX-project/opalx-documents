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

def prepare_tracking(run,emittance,mode,dt,steps,nx=128):
    run.mkdir(parents=True,exist_ok=False)
    text=(COMMON/f'emittance-{emittance}/benchmark.in').read_text()
    text=text.replace('FILE="../lattice.in"','FILE="../../../common/lattice.in"')
    text=text.replace(f'FNAME="../emittance-{emittance}-particles.dat"',f'FNAME="../../../common/emittance-{emittance}/particles.dat"')
    text=text.replace('REFPATHFNAME="reference-path.dat"','REFPATHFNAME="../../../common/reference-path.dat"')
    text,n=re.subn(r'MAXSTEPS=182825',f'MAXSTEPS={steps}',text);assert n==1
    text,n=re.subn(r'DT=\{[^}]+\}',f'DT={{{dt:.17g}}}',text);assert n==1
    for key in ['NX','NY']:text=re.sub(rf'{key}=128',f'{key}={nx}',text)
    assert 'PIPEMODE="NONE"' in text
    if mode=='off':
        text=text.replace('    RF0,RF1,RFGAP0,RFGAP1,\n','')
        assert 'RF0,RF1,RFGAP0,RFGAP1' not in text
    (run/'benchmark.in').write_text(text)
    dump(run/'case.json',{'emittance':emittance,'rf':mode,'dt_s':dt,'max_steps':steps,'particles':131072,'nx':nx,'ny':nx,'nz':763,
          'initial_particles_sha256':sha(COMMON/f'emittance-{emittance}/particles.dat'),'longitudinal_self_fields':False})

parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');args=parser.parse_args()
if args.prepare:
    for name,dt,steps,nx in [('base',2e-11,18283,128),('half-dt',1e-11,36566,128),('fine-grid',2e-11,18283,256)]:
        prepare_tracking(D/'runs'/name,90,'on',dt,steps,nx)
    sys.exit()
# Existing equal-length estimates are imported with their actual cohort/method labels.
windows=pd.read_csv(COMMON/'historical-window-summary.csv')
windows.to_csv(D/'historical-window-summary.csv',index=False)
rows=[]
for name in ['base','half-dt','fine-grid']:
    run=D/'runs'/name
    case=json.loads((run/'case.json').read_text());integrity=check_run(run,case['max_steps'])
    import h5py
    with h5py.File(run/'benchmark.h5','r') as f:
        g=f[max(f,key=lambda n:int(n.split('#')[-1]))]
        ids=g['id'][:].astype(int);order=np.argsort(ids)
        phase=np.column_stack([g[k][:][order] for k in ['x','y','z','px','py','pz']])
    if name=='base':base=phase
    delta=phase-base
    rows.append({'case':name,'dt_s':case['dt_s'],'nx':case['nx'],'steps':case['max_steps'],
        'max_position_difference_m':float(abs(delta[:,:3]).max()),'rms_position_difference_m':float(np.sqrt(np.mean(delta[:,:3]**2))),
        'max_normalized_momentum_difference':float(abs(delta[:,3:]).max())})
pd.DataFrame(rows).to_csv(D/'one-turn-discretization.csv',index=False)
dump(D/'status.json',{'status':'PASS_ONE_TURN_DISCRETIZATION_AND_HISTORICAL_WINDOWS','limitation':'One-turn state differences do not establish tune convergence. Historical windows retain their original estimator/cohort, not the new matched campaign.'})

# Equal 4-turn fits from the NEW matched RF pairs, with 0,2,4 turns discarded.
# Restrict to the same accepted initial-core cohort across all windows per axis.
from concurrent.futures import ProcessPoolExecutor
import analyze_naff_full10 as naff
from tune_analysis import load_stations,signals,reference_functions
functions,p0,orbit=reference_functions();summaries=[]
for e in [50,70,90]:
    with np.load(COMMON/f'emittance-{e}/labels.npz') as z:
        core_ids=z['source_row'][abs(z['s_initial_m'])<.15]
    for mode in ['on','off']:
        run=ROOT/'figure-02-tune-footprints'/'runs'/f'e{e}-rf-{mode}'
        check_run(run,182825)
        raw,_=load_stations(run);raw=raw[np.isin(raw['id'],core_ids)]
        ids,starts,counts=np.unique(raw['id'],return_index=True,return_counts=True)
        assert counts.min()>=64
        fits={}
        with ProcessPoolExecutor(max_workers=6) as pool:
            for skip in [0,16,32]:
                block=raw[starts[:,None]+skip+np.arange(32)]
                xx,yy=signals(block,functions,p0)
                for axis,z in [('x',xx),('y',yy)]:
                    z=z-z.mean(axis=1,keepdims=True)
                    futures=[pool.submit(naff.estimate_batch,z[i:i+512]) for i in range(0,len(z),512)]
                    values=[]
                    for future in futures:
                        v,events=future.result();assert not any(x['type']=='exception' for x in events);values.extend(v)
                    f=np.asarray(values);q=-8*f
                    j=np.arange(32);t=j-15.5;w=np.sin(np.pi*j/31)**4
                    phase=-8*np.sum(np.unwrap(np.angle(z),axis=1)*t,axis=1)/(2*np.pi*np.sum(t*t))
                    coh=abs(np.sum(z*w*np.exp(-2j*np.pi*f[:,None]*j),axis=1))/np.sum(abs(z*w),axis=1)
                    good=np.isfinite(q)&(q>.5)&(q<3.5)&(coh>.35)&(abs(q-phase)<.05)
                    fits[(axis,skip)]=(q,good)
        for axis in ['x','y']:
            common=np.logical_and.reduce([fits[(axis,k)][1] for k in [0,16,32]])
            assert common.sum()>100
            for skip in [0,16,32]:
                q=fits[(axis,skip)][0][common]
                summaries.append({'emittance':e,'rf':mode,'axis':axis,'fit_turns':4,'discarded_turns':skip/8,
                    'matched_core_count':int(common.sum()),'min_Q':float(q.min()),'q01_Q':float(np.quantile(q,.01)),
                    'median_Q':float(np.median(q)),'q99_Q':float(np.quantile(q,.99))})
        del raw
frame=pd.DataFrame(summaries);frame.to_csv(D/'matched-equal-window-tunes.csv',index=False)
fig,axes=plt.subplots(1,2,figsize=(7,2.8))
for ax,axis in zip(axes,['x','y']):
    for (e,mode),g in frame[frame.axis==axis].groupby(['emittance','rf']):
        ax.plot(g.discarded_turns,g.median_Q,'o-' if mode=='on' else 's--',label=f'{e}, RF {mode}')
    ax.set(xlabel='Discarded turns',ylabel='Core median $Q_'+axis+'$',xticks=[0,2,4]);ax.legend(fontsize=6,ncol=2)
save(fig,'matched-equal-window-sensitivity')
dump(D/'status.json',{'status':'PASS_DISCRETIZATION_AND_EQUAL_WINDOW_FITS','fit_turns':4,'discarded_turns':[0,2,4],
 'limitations':'One-turn timestep/mesh pilot is not tune convergence; equal-window changes mix genuine evolution and estimator sensitivity. Long-time convergence requires longer matched records.'})
