"""Validate matched short outputs and reduce native timing and device preflight."""
from pathlib import Path
import json,hashlib,re,tarfile
import numpy as np
import pandas as pd
import h5py
R=Path(__file__).resolve().parent;O=R/'analysis/results';O.mkdir(exist_ok=True);state=json.loads((R/'experiment-state.json').read_text());assert state['status']=='PASS';q=json.loads((R/'request.json').read_text());raw={};sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for n,h in q['inputs'].items():assert sha(R/n)==h,n
assert sha(R/'bin/opalx')==q['binary_sha256']
MASS=938.2720813;C=299792458.;beta=np.sqrt(1-(MASS/(MASS+300))**2);preflight=[]
for p in state['preflights']:
 for v in p['devices']:preflight.append(dict(variant=p['name'],**v))
pre=pd.DataFrame(preflight);assert all(v.selected_PCI.nunique()==1 for _,v in pre.groupby('rank'));assert pre.groupby('variant').selected_PCI.nunique().eq(2).all();assert pre.loc[pre.variant.eq('shared-ipc1'),'direct_hip_IPC_checked'].all();pre.to_csv(O/'device-preflight.csv',index=False)

def final(F):
 with h5py.File(F/'benchmark.h5','r')as f:
  g=f[max(f,key=lambda k:int(k.split('#')[-1]))];ids=g['id'][:];idx=np.argsort(ids);assert np.array_equal(ids[idx],np.arange(131072));a=np.column_stack([g[k][:][idx]for k in ['x','y','z','px','py','pz']]);assert np.isfinite(a).all();t=float(np.ravel(g.attrs['TIME'])[0]);assert abs(t-4096*2e-11)<1e-13;return a,t

def stats(F):
 text=(F/'benchmark.stat').read_text();columns=re.findall(r'&column\s+(.*?)&end',text,re.S);names=[re.search(r'name\s*=\s*([^,\s]+)',c)[1].strip('"')for c in columns];end=re.search(r'&data\s+.*?&end',text,re.S).end();rows=[]
 for line in text[end:].splitlines():
  v=line.split()
  if len(v)==len(names):
   try:rows.append(list(map(float,v)))
   except ValueError:pass
 f=pd.DataFrame(rows,columns=names);assert len(f)==5 and np.isfinite(f.to_numpy()).all() and f.numParticles.eq(131072).all();return f

def probe(path,require_all=True):
 with h5py.File(path,'r')as f:
  arrays={k:np.concatenate([g[k][:]for g in f.values()])for k in ['id','time','px','py','pz']}
 f=pd.DataFrame(arrays).sort_values(['id','time']).groupby('id',sort=True).first();assert len(f.index)==f.index.nunique() and f.index.min()>=0 and f.index.max()<131072;assert not require_all or np.array_equal(f.index,np.arange(131072));assert np.isfinite(f.to_numpy()).all();f['E_MeV']=MASS*np.expm1(.5*np.log1p(f.px**2+f.py**2+f.pz**2));return f

def moments(s,de):return dict(particles=len(s),mean_s_m=float(np.mean(s)),sigma_s_m=float(np.std(s)),mean_dE_MeV=float(np.mean(de)),sigma_E_MeV=float(np.std(de)),correlation=float(np.corrcoef(s,de)[0,1]))
rows=[];timers=[];beam=[];statrows=[];long=[];hist={};base=None;baseStat=None;baseLong=None;baseGapIDs=None;baseTime=None
for p in state['runs']:
 F=Path(p['folder']);name=p['name'];case=json.loads((F/'case.json').read_text());a,t=final(F);st=stats(F)
 for line in(F/'timing.dat').read_text().splitlines():
  m=re.match(r'^(.*?)\.+\s+(\d+)\s+(.+)$',line.strip())
  if not m:continue
  vals=list(map(float,m[3].split()))
  if len(vals)==3:
   assert int(m[2])==2 and np.isfinite(vals).all();timers.append(dict(variant=name,timer=m[1].strip(),wall_max_s=vals[0],wall_min_s=vals[1],wall_avg_s=vals[2]))
 if base is None:base=a;baseStat=st;baseTime=t
 assert t==baseTime
 assert list(st)==list(baseStat) and np.array_equal(st.t,baseStat.t)
 scale=np.std(base,axis=0);sp=np.std(a,axis=0);rms=np.sqrt(np.mean((a-base)**2,axis=0))
 for i,k in enumerate(['x','y','z','px','py','pz']):beam.append(dict(variant=name,coordinate=k,reference_spread=float(scale[i]),spread_relative_change=float(sp[i]/scale[i]-1),rms_delta_over_spread=float(rms[i]/scale[i]),max_abs_delta=float(abs(a[:,i]-base[:,i]).max())))
 for k in st:
  delta=abs(st[k].to_numpy()-baseStat[k].to_numpy());denom=float(abs(baseStat[k]).max());statrows.append(dict(variant=name,metric=k,samples=len(st),max_abs_delta=float(delta.max()),max_delta_over_reference_max=float(delta.max()/denom)if denom else None))
 station=probe(F/'station-1.h5');s=-beta*C*(station.time-case['reference_period_s']/8);de=station.E_MeV-300.;m=moments(s,de);assert 1.35<=m['sigma_s_m']<=1.65 and .54<=m['sigma_E_MeV']<=.66 and abs(m['mean_s_m'])<.10 and abs(m['mean_dE_MeV'])<.03
 gap=probe(F/'rf-gap-0.h5',require_all=False);assert len(gap)>100000
 if baseGapIDs is None:baseGapIDs=gap.index.to_numpy()
 assert np.array_equal(gap.index,baseGapIDs)
 phi=np.angle(np.exp(1j*(2*np.pi*case['rf']['frequency_Hz']*gap.time+case['rf']['phase_offsets_rad'][0])));mean=float(np.angle(np.mean(np.exp(1j*phi))));sigma=float(np.std(np.angle(np.exp(1j*(phi-mean)))));assert abs(mean)<.05 and .06<=sigma<=.22
 long.append(dict(variant=name,**m,first_gap_particles=len(gap),first_gap_phase_mean_rad=mean,first_gap_phase_sigma_rad=sigma))
 hist[name]=np.histogram2d(s,de,bins=[np.linspace(-6.2,6.2,125),np.linspace(-2.5,2.5,101)])[0]
 longarray=np.column_stack([station.time,station.E_MeV]);
 if baseLong is None:baseLong=longarray
 rows.append(dict(variant=name,status='PASS',final_particles=len(a),final_time_s=t,statistics_records=len(st),max_spread_relative_change=float(abs(sp/scale-1).max()),max_rms_delta_over_spread=float((rms/scale).max()),max_station_time_delta_s=float(abs(longarray[:,0]-baseLong[:,0]).max()),max_station_energy_delta_MeV=float(abs(longarray[:,1]-baseLong[:,1]).max())))
 text=(F/'run.log').read_text();counts=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',text);assert counts and int(counts[1])==4096
 for n in ['benchmark.h5','benchmark.stat','timing.dat','run.log','run-rank-1.log','case.json','station-1.h5','rf-gap-0.h5']:raw[str(F/n)]=dict(bytes=(F/n).stat().st_size,sha256=sha(F/n))
 # Preserve actual Kokkos configuration and task environment without profiling hooks.
 config=[]
 for rank in [0,1]:
  txt=(F/('run-rank-%d.log'%rank)).read_text();lines=txt.splitlines();start=next((i for i,line in enumerate(lines)if'Kokkos Version'in line),0);config+=['RANK '+str(rank)]+lines[start:start+100];env=F/('environment-rank-%d.json'%rank);raw[str(env)]=dict(bytes=env.stat().st_size,sha256=sha(env));(O/(name+'-environment-rank-%d.json'%rank)).write_text(env.read_text())
 (O/(name+'-kokkos-configuration.txt')).write_text('\n'.join(config)+'\n')
pd.DataFrame(rows).to_csv(O/'beam-validation.csv',index=False);pd.DataFrame(beam).to_csv(O/'matched-particles.csv',index=False);pd.DataFrame(statrows).to_csv(O/'statistics-comparison.csv',index=False);pd.DataFrame(long).to_csv(O/'longitudinal-and-first-gap.csv',index=False);np.savez_compressed(O/'station1-longitudinal-histograms.npz',**hist)
timers=pd.DataFrame(timers);timers.to_csv(O/'native-timers.csv',index=False);wide=timers.pivot(index='timer',columns='variant',values='wall_max_s');wide['visibility_change_percent']=100*(wide['shared-ipc0']/wide['original-ipc0']-1);wide['IPC_change_percent']=100*(wide['shared-ipc1']/wide['shared-ipc0']-1);wide['total_change_percent']=100*(wide['shared-ipc1']/wide['original-ipc0']-1);wide.to_csv(O/'timing-comparison.csv')
summary=dict(status='PASS',job=state['job'],workload_wall_s=state['workload_wall_s'],steps=4096,nominal_turns=case['nominal_turns'],binary_sha256=q['binary_sha256'],source_fingerprint=q['source_fingerprint'],beam_validation=rows,longitudinal=long,devices=preflight,timing=wide.loc['mainTimer'].to_dict(),limits=['Short0.224turninterval; station1 coversallparticles; firstgap phaseusesonlyparticlescrossingitaftert0 (leadingtailmaystartbeyondgap);secondRFgap/fullturn/NAFFnotvalidated.','Onlyonecaptureperlaunchvariant; node/clockuncertainty notestimated.','Nativecomponenttimersoverlap; separate cumulative rank maxima are not an additive globalcriticalpath.','Preflight validates actual distinct devices, directHIPIPC handles andGPU-bufferMPI; it is not a trace of production MPI transport.'])
(O/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(O/'raw-references.json').write_text(json.dumps(raw,indent=2)+'\n');files=sorted(p for p in O.iterdir()if p.is_file()and p.name!='SHA256SUMS');(O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.name)for p in files));print('SUMMARY='+json.dumps(summary),flush=True);print(wide.to_string(),flush=True)
