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

from reference import Model
parser=argparse.ArgumentParser();parser.add_argument('--prepare',action='store_true');parser.add_argument('--prepare-refinement',action='store_true');args=parser.parse_args()
if args.prepare or args.prepare_refinement:
    template=(COMMON/'cof-template.in').read_text()
    specs=([(e,5e-10,1,fd) for e in [450,600] for fd in [1e-5,1e-4]] if args.prepare_refinement else [(e,d,1,1e-6) for e in [300,450,600] for d in [1e-9,5e-10]]+[(300,5e-10,2,1e-6)])
    for energy,dt,ranks,fd in specs:
        name=f'E{energy}-dt{dt:.0e}-np{ranks}'+(f'-fd{fd:.0e}' if args.prepare_refinement else '')
        run=D/'runs'/name;run.mkdir(parents=True,exist_ok=False)
        p=math.sqrt(energy*.001*(energy*.001+2*.9382720813));p300=math.sqrt(.3*(.3+2*.9382720813))
        radius=(12-.66356887987086954)*(p/p300)**(1/(7.630003+1))
        text=template
        for key,value in [('PC',p),('DT',dt),('X',radius-12),('PX',.13417486829090361*p/.9382720813)]:
            text,n=re.subn(r'(?m)^    '+key+r'=[^,\n]+,',f'    {key}={value:.17g},',text);assert n==1,(key,n)
        if args.prepare_refinement:
            bg=p/.9382720813
            text,n=re.subn(r'FDSTEP=\{[^}]+\}',f'FDSTEP={{{fd:.17g},{fd*bg:.17g},{fd:.17g},{fd*bg:.17g}}}',text);assert n==1
        text=text.replace('FILE="../lattice.in"','FILE="../../../common/lattice.in"').replace('OUTPUT="emittance-90.json"','OUTPUT="orbit.json"')
        (run/'benchmark.in').write_text(text)
        dump(run/'case.json',{'energy_MeV':energy,'dt_s':dt,'ranks':ranks,'fd_m':fd})
    sys.exit()
rows=[];references={}
for run in sorted((D/'runs').iterdir()):
    assert (run/'COMPLETED').exists(),run
    case=json.loads((run/'case.json').read_text());o=json.loads((run/'orbit.json').read_text())
    if o.get('schema')=='opalx.closed_orbits':
        assert o['schema_version']==1 and len(o['orbits'])==1
        record=o['orbits'][0];tunes=record['optics']['full_tunes']
        available=tunes['status']=='available'
        o={'converged':record['solver']['status']=='converged','stability':record['optics']['stability'],
           'residual':record['solution']['closure_residual'],'coordinates':record['solution']['section_coordinates'],
           'full_tunes':{'horizontal':tunes['horizontal_radial'] if available else float('nan'),'vertical':tunes['vertical'] if available else float('nan')}}
    assert o['converged'],run
    case.setdefault('fd_m',1e-6)
    assert max(abs(x) for x in o['residual'])<1e-9,(run,o['residual'])
    energy=case['energy_MeV']
    if energy not in references:references[energy]=Model(energy,step=.0005).solve()
    ref=references[energy]
    q=[o['full_tunes'][k] for k in ['horizontal','vertical']]
    rows.append(dict(**case,stability=o['stability'],Qx=q[0],Qy=q[1],reference_Qx=ref['tunes'][0],reference_Qy=ref['tunes'][1],
                     radius_m=12+o['coordinates'][0],reference_radius_m=ref['radius_m'],radius_error_m=12+o['coordinates'][0]-ref['radius_m'],
                     error_Qx=q[0]-ref['tunes'][0],error_Qy=q[1]-ref['tunes'][1],residual=max(abs(x) for x in o['residual'])))
df=pd.DataFrame(rows);df.to_csv(D/'optics.csv',index=False)
valid=df.dropna(subset=['Qx','Qy'])
assert valid[['error_Qx','error_Qy']].abs().to_numpy().max()<1e-4
assert df.radius_error_m.abs().max()<1e-5
parallel=df[(df.energy_MeV==300)&(df.dt_s==5e-10)]
assert parallel.Qx.max()-parallel.Qx.min()<1e-7 and parallel.Qy.max()-parallel.Qy.min()<1e-7
fig,axes=plt.subplots(1,3,figsize=(9,2.7))
g=df[(df.ranks==1)&(df.dt_s==5e-10)]
axes[0].plot(g.energy_MeV,g.radius_m,'o-',label='OPALX')
axes[0].plot(g.energy_MeV,g.reference_radius_m,'k+',ms=9,label='Independent model')
axes[0].set(xlabel='Kinetic energy [MeV]',ylabel='Closed-orbit radius at launch [m]');axes[0].legend(fontsize=7)
for ax,plane in zip(axes[1:],['x','y']):
    one=df[df.ranks==1]
    for (dt,fd),g in one.groupby(['dt_s','fd_m']):ax.plot(g.energy_MeV,g['Q'+plane],'o-',label=f'{dt*1e9:g} ns, FD {fd:g} m')
    g=one[one.dt_s==one.dt_s.min()];ax.plot(g.energy_MeV,g['reference_Q'+plane],'k+',ms=9,label='Independent polar model')
    ax.set(xlabel='Kinetic energy [MeV]',ylabel='$Q_'+plane+'$');ax.ticklabel_format(useOffset=False);ax.legend(fontsize=7)
complete=set(valid.energy_MeV)=={300,450,600}
save(fig,'optics' if complete else 'optics-partial')
dump(D/'status.json',{'status':'PASS_WITH_FD_SENSITIVITY' if complete else 'PARTIAL_TUNE_AVAILABILITY','comparison':'native OPALX vs independent equations, not native PyFFA','max_tune_difference':float(valid[['error_Qx','error_Qy']].abs().to_numpy().max()),'unavailable_cases':df.loc[df.Qx.isna(),['energy_MeV','dt_s','fd_m','stability']].to_dict('records'),'limitation':'Original high-energy finite-difference maps fail unit-circle test; only available full tunes plotted.'})
