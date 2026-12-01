#!/usr/bin/env python3
"""Small end-to-end tracker checks, not the production benchmark input."""
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,sys
import h5py
import numpy as np
import pandas as pd
REPO=Path('/Users/adelmann/git/opalx');OUT=Path(__file__).resolve().parent
BASE=REPO/'output/prab-external-timers-20261130/lumi-profile'
sys.path.insert(0,str(REPO/'tools'))
from analyse_external_fields import read_timing

root=OUT/'tracker-checks';root.mkdir(exist_ok=True)
shutil.copyfile(REPO/'output/prab-field-skips-20261130/tracker-checks/reference-path.dat',root/'reference-path.dat')
source=REPO/'output/prab-rf-lumi-inputs-20261127/prepared'
shutil.copyfile(source/'lattice.in',root/'lattice.in')
with(source/'emittance-50-particles.dat').open()as f:
    lines=[next(f)for _ in range(130)]
(root/'emittance-50-particles.dat').write_text('128\n'+''.join(lines[1:]))
template=(BASE/'evidence/emittance-50/outputs/smok-24145110/benchmark.in').read_text()
for old,new in [('NPARTDIST=131072','NPARTDIST=128'),('NALLOC=131072','NALLOC=128'),
                ('MAXSTEPS=22854','MAXSTEPS=160'),('NX=128','NX=16'),('NY=128','NY=16'),('NZ=763','NZ=128')]:
    assert old in template,old;template=template.replace(old,new)
template=re.sub(r'BCHARGE=[^,;]+','BCHARGE=1e-15',template)
env=dict(os.environ,OMP_NUM_THREADS='1',OMP_PROC_BIND='false',OPENBLAS_NUM_THREADS='1',
         VECLIB_MAXIMUM_THREADS='1',OPALX_PROFILE_EXTERNAL_FIELDS='1',OPALX_PROFILE_TRACKING='1')
rows=[]
for ranks in [1,2,4]:
    for monitor in [False,True]:
        folder=root/('n%s-monitor%s'%(ranks,int(monitor)));folder.mkdir(exist_ok=True)
        ref=folder/'reference-path.dat'
        if not ref.exists():ref.symlink_to('../reference-path.dat')
        deck=template
        if monitor:
            deck=deck.replace('PRAB_RING: RING=(', 'CHECK_MON: MONITOR, L=0.01, X=0, Y=0, Z=0.01, THETA=0, PHI=0, PSI=0, OUTFN="active-monitor";\nPRAB_RING: RING=(')
            deck=deck.replace('RF0,RF1,RFGAP0,RFGAP1,','RF0,RF1,RFGAP0,RFGAP1,CHECK_MON,')
        (folder/'benchmark.in').write_text(deck)
        cmd=['/opt/homebrew/bin/mpiexec','--host','localhost:4','--map-by','slot','--bind-to','none',
             '-n',str(ranks),str(REPO/'build_openmp/bin/opalx'),'--info','1','--2D5BatchSize','16','benchmark.in']
        print('RUN',ranks,'monitor',monitor,flush=True)
        with(folder/'run.log').open('w')as log:
            subprocess.run(cmd,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300)
        timers=read_timing(folder/'timing.dat')
        for name in ['Trk step','Trk space charge','Trk external','Trk apertures','Trk probes','Trk output','Ref frame','Apt mark','Probe kernel','Psn batch reset']:
            assert timers[name]['wall_max_s']>0,(ranks,monitor,name)
        assert timers['Apt frames']['wall_max_s']==0
        assert timers['Psn reset']['wall_max_s']==0
        measured=timers['Ext monitor pass']['wall_max_s']
        assert (measured>0)==monitor,(ranks,monitor,measured)
        assert timers['Ext FFA zero']['wall_max_s']==0
        assert timers['Ext FFA nonzero']['wall_max_s']>0
        with h5py.File(folder/'benchmark.h5','r')as f:
            g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
            assert len(g['id'])==128 and np.isfinite(g['x'][:]).all()
        assert (folder/'station-0.h5').exists(),'Passive PROBE disabled'
        with h5py.File(folder/'station-0.h5','r')as f:
            probe=sum(len(g['id'])for g in f.values())
        assert probe>0,'No passive PROBE crossings'
        crossings=0
        if monitor:
            with h5py.File(folder/'active-monitor.h5','r')as f:
                crossings=sum(len(g['id'])for g in f.values())
            assert crossings>0,'Real MONITOR lost its records'
        rows.append(dict(ranks=ranks,has_monitor=monitor,status='PASS',monitor_wall_s=measured,
                         monitor_crossings=crossings,probe_crossings=probe,final_particles=128,command=cmd))
        (OUT/'tracker-check-results.json').write_text(json.dumps(rows,indent=2)+'\n')
pd.DataFrame(rows).drop(columns=['command']).to_csv(OUT/'tracker-check-results.csv',index=False)
print('PASS all6 real tracker checks',flush=True)
