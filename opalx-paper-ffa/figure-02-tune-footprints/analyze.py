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

parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');parser.add_argument('--emittance',type=int,choices=[50,70,90]);parser.add_argument('--gate',action='store_true');parser.add_argument('--check-gate',action='store_true');parser.add_argument('--combine',action='store_true');args=parser.parse_args()

if args.combine:
    from matplotlib.colors import LogNorm
    hist={};edges=np.linspace(2,3.4,141);rows=[]
    for e in [50,70,90]:
        assert json.loads((D/f'status-e{e}.json').read_text())['status']=='PASS_MATCHED_OPALX_RF_PAIR'
        rows.append(pd.read_csv(D/f'core-tunes-e{e}.csv'))
        for mode in ['on','off']:
            df=pd.read_csv(D/f'tunes-e{e}-rf-{mode}.csv.gz');g=df[df.valid_x&df.valid_y]
            hist[e,mode]=np.histogram2d(g.Qx,g.Qy,bins=[edges,edges])[0]
    vmax=max(float(h.max()) for h in hist.values())
    fig,axes=plt.subplots(3,2,figsize=(7,9),sharex=True,sharey=True,layout='constrained')
    hull=pd.read_csv(COMMON/'zhou-hulls.csv')
    for row,e in enumerate([50,70,90]):
        h=hull[hull.emittance==e]
        for col,mode in enumerate(['on','off']):
            ax=axes[row,col];H=hist[e,mode]
            m=ax.pcolormesh(edges,edges,np.ma.masked_less(H.T,1),norm=LogNorm(vmin=1,vmax=max(vmax,2)),cmap='viridis',rasterized=True)
            ax.plot(h.Qx,h.Qy,color='tab:red',lw=1.1,label='Zhou et al. hull')
            ax.text(.04,.96,f'{e} $\\pi$ mm mrad, RF {mode}',transform=ax.transAxes,va='top',fontsize=9)
            ax.set(xlim=(2,3.4),ylim=(2,3.4),aspect='equal')
            if col==0:ax.set_ylabel('$Q_y$')
            if row==2:ax.set_xlabel('$Q_x$')
            ax.legend(fontsize=7,loc='lower right')
    fig.colorbar(m,ax=axes,label='Particles per bin',fraction=.025,pad=.025)
    save(fig,'tune-footprints')
    pd.concat(rows,ignore_index=True).to_csv(D/'core-tunes.csv',index=False)
    dump(D/'status.json',{'status':'PASS_MATCHED_THREE_EMITTANCE_RF_COMPARISON','longitudinal_self_fields':False,'published_hulls':'qualitative only','same_color_scale':True})
    sys.exit()

if args.prepare:
    for mode in ['on','off']:
        prepare_tracking(D/'runs'/f'e{args.emittance}-rf-{mode}',args.emittance,mode,2e-11,182825)
    sys.exit()
if args.check_gate:
    integrity=check_run(D/'gate'/'smoke',32)
    df=read_stat(D/'gate'/'smoke')
    dump(D/'gate'/'VALIDATED.json',integrity)
    print('PASS: native smoke, 32 steps, 131072 particles retained, finite phase space')
    sys.exit()
if args.gate:
    prepare_tracking(D/'gate'/'smoke',90,'on',2e-11,32)
    sys.exit()
from concurrent.futures import ProcessPoolExecutor
import importlib.metadata as metadata
import analyze_naff_full10 as naff
from tune_analysis import load_stations,reference_functions
if metadata.version('nafflib')!='2.1.1':raise RuntimeError('Expected validated nafflib2.1.1')
functions,p0,orbit=reference_functions();q0=np.asarray(orbit['tunes'])
emittances=[args.emittance] if args.emittance else [50,70,90]
for e in emittances:
    winners=[]
    for mode in ['on','off']:
        run=D/'runs'/f'e{e}-rf-{mode}';integrity=check_run(run,182825)
        with np.load(COMMON/f'emittance-{e}/labels.npz') as z:
            labels=pd.DataFrame({k:z[k] for k in ['id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps','delta_E_initial_MeV']})
        labels['id']=labels.source_row
        raw,counts=load_stations(run)
        with ProcessPoolExecutor(max_workers=6) as pool:
            naff.POOL=pool;naff.CURRENT={'events':[]}
            fitted=naff.fit_all_naff(raw,functions,p0).merge(labels,on='id',validate='one_to_one')
        assert not any(n['type']=='exception' for n in naff.CURRENT['events'])
        fitted.to_csv(D/f'tunes-e{e}-rf-{mode}.csv.gz',index=False)
        core=abs(fitted.s_initial_m)<.15
        for axis,bare in zip(['x','y'],q0):
            good=fitted.loc[core&fitted['valid_'+axis],'Q'+axis];assert len(good)>0
            winners.append({'emittance':e,'rf':mode,'axis':axis,'bare_Q':bare,'core_min_Q':good.min(),'core_q01':good.quantile(.01),
                'core_median':good.median(),'core_q99':good.quantile(.99),'accepted_core':len(good)})
        dump(run/'integrity.json',integrity)
    pd.DataFrame(winners).to_csv(D/f'core-tunes-e{e}.csv',index=False)
    dump(D/f'status-e{e}.json',{'status':'PASS_MATCHED_OPALX_RF_PAIR','emittance':e,'fit':'all79..81 records, no discard, NAFF Hann2',
        'published_hull':'qualitative; exact reference production ensemble unavailable','RF_pair_initial_particles_identical':True,'longitudinal_self_fields':False})
