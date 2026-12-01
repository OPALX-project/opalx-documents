#!/usr/bin/env python3
"""Static verification only: no OPALX, srun or sbatch invocation."""
from pathlib import Path
import argparse,json,re,hashlib
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--before',type=Path,required=True);a=p.parse_args();base=a.base;before=a.before
report=json.loads((base/'analysis/rf-input-preparation-20261127.json').read_text());assert report['simulation_jobs_submitted'] is False
lat=(base/'lattice.in').read_text();oldlat=(before/'lattice.in').read_text()
assert re.search(r'REAL\s+MAXYPOWER=5;',lat)
for name in [f'C{c:02d}_{i}' for c in range(16) for i in range(5)]:
 pattern=r'(?m)^'+name+r':.*?;';assert re.search(pattern,lat,re.S)[0]==re.search(pattern,oldlat,re.S)[0]
assert len(re.findall(r'MAX_Y_POWER=MAXYPOWER',lat))==80
for name in ['RF0','RF1']:
 block=re.search(r'(?m)^'+name+r':.*?;',lat,re.S)[0];assert 'VARIABLE_RF_CAVITY' in block and re.search(r'L=0\.05',block)
for name in ['RFAMPLITUDE0','RFAMPLITUDE1']:
 block=re.search(r'(?m)^'+name+r':.*?;',lat,re.S)[0];assert float(re.search(r'P0=([^;]+)',block)[1])==1.2
rows=[]
for e in [50,70,90]:
 case='emittance-'+str(e);d=base/case
 cofname=case+'-cof.in'
 if (d/cofname).exists():assert (d/cofname).read_bytes()==(before/case/cofname).read_bytes()
 particle=base/(case+'-particles.dat');x=np.loadtxt(str(particle),skiprows=2);assert x.shape==(131072,6) and np.isfinite(x).all()
 with particle.open() as f:assert int(f.readline())==131072 and f.readline().split()==['x','px','y','py','z','pz']
 pmag=np.linalg.norm(x[:,[1,3,5]],axis=1);energy=938.2720813*np.expm1(.5*np.log1p(pmag*pmag));assert abs(energy.mean()-300)<1e-10 and abs(energy.std()-.6)<1e-10
 assert hashlib.sha256(particle.read_bytes()).hexdigest()==next(r['particles_sha256'] for r in report['cases'] if r['emittance']==e)
 with np.load(str(base/'analysis'/(case+'-source-labels.npz'))) as f,np.load(str(before/'analysis'/(case+'-source-labels.npz'))) as old:
  for key in old.files:assert np.array_equal(f[key],old[key]),(e,key)
  assert np.max(abs(energy[f['source_row']]-300-f['delta_E_initial_MeV']))<1e-10
 for mode in ['prod','smok','zero']:
  text=(d/(case+'-'+mode+'.in')).read_text();meta=json.loads((d/(case+'-'+mode+'.json')).read_text());oldtext=(before/case/(case+'-'+mode+'.in')).read_text()
  members=re.search(r'PRAB_RING:\s*RING=\((.*?)\);',text,re.S)[1].replace('\n','').replace(' ','').split(',')
  for key in ['RF0','RF1','RFGAP0','RFGAP1']:assert members.count(key)==1
  assert text.count('CALL, FILE="../lattice.in";')==1 and ('FNAME="../'+case+'-particles.dat"') in text
  assert 'PIPEMODE="NONE"' in text and 'FFT2D5MODEL="ORIGINAL"' in text
  for field in ['NX=128','NY=128','NZ=763','NPARTDIST=131072','NALLOC=131072']:assert field in text
  assert re.search(r'BCHARGE=([^,;]+)',text)[1]==re.search(r'BCHARGE=([^,;]+)',oldtext)[1]
  steps=int(re.search(r'MAXSTEPS=(\d+)',text)[1]);assert steps==(22854 if mode=='smok' else 182825);assert meta['max_steps']==steps
  assert meta['rms_kinetic_energy_spread_MeV']==.6 and meta['rf']['total_voltage_per_turn_V']==120000
  assert abs(meta['dt_s']-2e-11)<1e-25
 rows.append(dict(emittance=e,count=len(x),mean_energy_MeV=float(energy.mean()),rms_energy_spread_MeV=float(energy.std())))
print(json.dumps(dict(status='STATIC_PASS_NOT_TRACKED',simulation_jobs_submitted=False,cases=rows,magnet_statements_preserved=80,smoke_steps=22854,production_steps=182825),indent=2))
