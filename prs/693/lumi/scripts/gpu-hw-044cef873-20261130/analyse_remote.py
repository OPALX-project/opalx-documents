#!/usr/bin/env python3
"""Reduce ROCm captures beside their raw files; copy only compact evidence."""
from pathlib import Path
import json,hashlib,re,subprocess,csv
import numpy as np
import pandas as pd
import h5py
R=Path(__file__).resolve().parent;O=R/'analysis';O.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=json.loads((R/'profile-state.json').read_text());m=json.loads((R/'memory-state.json').read_text());occ=json.loads((R/'occupancy-state.json').read_text())
assert s['status']==m['status']==occ['status']=='PASS'
phases={x['name']:x for x in s['phases']if x.get('status')=='PASS'}
def single(folder,pattern):
 p=list(Path(folder).rglob(pattern));assert len(p)==1,(folder,pattern,len(p));return p[0]
trace_dir=Path(phases['trace']['folder'])/'hardware';trace_file=single(trace_dir,'*kernel_trace.csv')
t=pd.read_csv(trace_file);t['duration_ns']=t.End_Timestamp-t.Start_Timestamp;assert t.duration_ns.ge(0).all()
c=t.loc[t.Kernel_Name.eq('Boris::spatialCandidates')].sort_values('Start_Timestamp');assert len(c)==512
begin=int(c.iloc[100].Start_Timestamp);end=int(c.iloc[-1].End_Timestamp)
w=t.loc[(t.Start_Timestamp<end)&(t.End_Timestamp>begin)].copy();w['start']=np.maximum(w.Start_Timestamp,begin);w['end']=np.minimum(w.End_Timestamp,end);w['duration_ns']=w.end-w.start

def group(n):
 if 'Enge'in n:return 'Enge fringe'
 if 'rotateBunchTo'in n or 'transformBunchTo'in n:return 'External frame transforms'
 if 'PROBE'in n:return 'Probe diagnostics'
 if 'spatialCandidates'in n:return 'Field candidate scan'
 if 'ScalingFFAMagnet'in n:return 'Other FFA arithmetic'
 if any(x in n for x in ['FFT2D5','fft_','fft2d','rocfft','2D5']):return '2D5 / FFT kernels'
 return 'Other kernels'
w['category']=w.Kernel_Name.map(group)
byname=w.groupby('Kernel_Name').agg(calls=('duration_ns','size'),gpu_ns=('duration_ns','sum'),mean_ns=('duration_ns','mean'),private_bytes=('Private_Segment_Size','max'),group_bytes=('Group_Segment_Size','max')).sort_values('gpu_ns',ascending=False)
byname['gpu_share_percent']=100*byname.gpu_ns/byname.gpu_ns.sum();byname.to_csv(O/'steady-kernels.csv')
bygroup=w.groupby('category').agg(calls=('duration_ns','size'),gpu_ns=('duration_ns','sum')).sort_values('gpu_ns',ascending=False);bygroup['gpu_share_percent']=100*bygroup.gpu_ns/bygroup.gpu_ns.sum();bygroup.to_csv(O/'steady-kernel-groups.csv')
def union_ns(a,b):
 data=sorted((int(x),int(y))for x,y in zip(a,b));total=0;first=last=None
 for x,y in data:
  if first is None:first,last=x,y
  elif x>last:total+=last-first;first,last=x,y
  else:last=max(last,y)
 return total+(last-first if first is not None else 0)
busy=union_ns(w.start,w.end);span=end-begin
bins=[]
for lo in np.arange(begin,end,50_000_000,dtype=np.int64):
 hi=min(int(lo)+50_000_000,end);z=w.loc[(w.start<hi)&(w.end>lo)]
 active=union_ns(np.maximum(z.start,lo),np.minimum(z.end,hi))
 bins.append(dict(time_s=(int(lo)-begin)/1e9,kernel_busy_percent=100*active/(hi-int(lo))))
pd.DataFrame(bins).to_csv(O/'steady-busy-timeline.csv',index=False)
# Counter names are demangled; the trace in the same pass supplies Kokkos labels.
all_counter=[];raw_sources=[trace_file]
for label,folder in [(name,Path(p['folder'])/'hardware')for name,p in phases.items()if name.startswith('counter-')]+[('occupancy',Path(occ['folder'])/'hardware')]:
 counter=single(folder,'*counter_collection.csv');raw_sources.append(counter)
 v=pd.read_csv(counter)
 def label_counter(name):
  if 'Enge::functionHost' in name:return 'Enge::functionHost()'
  if 'CoordinateSystemTrafo::rotateBunchTo' in name:return 'rotateBunchTo'
  if 'CoordinateSystemTrafo::transformBunchTo' in name:return 'transformBunchTo'
  if 'ParallelTracker::forEachElementInBunchFrame' in name:return 'Boris::spatialCandidates'
  if 'FieldEvaluator::evaluate' in name:
   match=re.search(r'FieldEvaluator::evaluate.*?\{lambda[^}]*#(\d+)\}',name)
   assert match,name
   return {'1':'ScalingFFAMagnet::getCylindricalCoordinates()','2':'ScalingFFAMagnet::phiSpiral','3':'ScalingFFAMagnet::getFieldValue()'}[match[1]]
  raise ValueError('Unmapped compiled counter kernel: '+name)
 # SDK0.5 counter-only capture retains C++ functor names, not renamed trace labels.
 # Source lambda order is fixed by the verified binary; preserve original names too.
 v['kokkos_label']=v.Kernel_Name.map(label_counter)
 v['phase']=label;all_counter.append(v)
all_counter=pd.concat(all_counter,ignore_index=True);all_counter.to_csv(O/'counter-samples.csv',index=False)
reg=all_counter.groupby('kokkos_label').agg(samples=('Counter_Name','size'),VGPR=('VGPR_Count','max'),SGPR=('SGPR_Count','max'),private_scratch_bytes=('Scratch_Size','max'),workgroup=('Workgroup_Size','max'),grid=('Grid_Size','max'));reg.to_csv(O/'registers-and-scratch.csv')
metrics=all_counter.groupby(['kokkos_label','Counter_Name']).Counter_Value.agg(['count','min','median','max']);metrics.to_csv(O/'counter-summary.csv')
# Exact byte sizes use the installed SDK's FetchSize/WriteSize metrics, in KiB.
v=all_counter.loc[all_counter.phase.eq('occupancy')].copy();v['duration_s']=(v.End_Timestamp-v.Start_Timestamp)/1e9
wide=v.pivot_table(index=['Dispatch_Id','kokkos_label','duration_s','Grid_Size'],columns='Counter_Name',values='Counter_Value',aggfunc='first').reset_index()
assert {'OccupancyPercent','FetchSize','WriteSize'}<=set(wide)
assert np.isfinite(wide[['OccupancyPercent','FetchSize','WriteSize']].to_numpy()).all()
wide['HBM_read_GB_s']=wide.FetchSize*1024/wide.duration_s/1e9;wide['HBM_write_GB_s']=wide.WriteSize*1024/wide.duration_s/1e9
wide['HBM_bytes_per_thread']=(wide.FetchSize+wide.WriteSize)*1024/wide.Grid_Size
wide.to_csv(O/'occupancy-and-memory-dispatches.csv',index=False)
wide.groupby('kokkos_label')[['OccupancyPercent','FetchSize','WriteSize','HBM_read_GB_s','HBM_write_GB_s','HBM_bytes_per_thread']].median().to_csv(O/'occupancy-and-memory.csv')
# Validate matched 512-step final states. The 128-step counter replay is checked separately.
def particles(folder,steps):
 with h5py.File(Path(folder)/'benchmark.h5','r')as f:
  g=f[max(f,key=lambda k:int(k.split('#')[-1]))];ids=g['id'][:];order=np.argsort(ids);assert np.array_equal(ids[order],np.arange(131072))
  a=np.column_stack([g[k][:][order]for k in ['x','y','z','px','py','pz']]);assert np.isfinite(a).all()
  time=float(np.ravel(g.attrs['TIME'])[0]);assert abs(time-steps*2e-11)<2e-13
 return a,time
baseline,base_time=particles(phases['clean']['folder'],512);validation=[]
for name,folder in [(n,p['folder'])for n,p in phases.items()]+[('memory-clean',m['folder'])]:
 a,tm=particles(folder,512);assert tm==base_time;scale=np.std(baseline,axis=0);rms=np.sqrt(np.mean((a-baseline)**2,axis=0))
 validation.append(dict(phase=name,particles=len(a),time_s=tm,max_spread_relative_change=float(abs(np.std(a,axis=0)/scale-1).max()),max_RMS_delta_over_spread=float((rms/scale).max())))
particles(occ['folder'],128);pd.DataFrame(validation).to_csv(O/'beam-validation.csv',index=False)
selection=json.loads((Path(m['telemetry'])/'device-selection.json').read_text());assert selection['status']=='PASS'
rows=[json.loads(x)for x in (Path(m['telemetry'])/'telemetry.jsonl').read_text().splitlines()];samples=[]
for x in rows:
 for card,values in x['readings'].items():
  d=dict(timestamp_ns=x['timestamp_ns'],phase=x['phase'],card=card)
  for k,value in values.items():
   if 'Total Memory'in k:d['total_bytes']=int(value)
   elif 'Used Memory'in k:d['used_bytes']=int(value)
   elif 'GPU use'in k:d['gpu_use_percent']=float(str(value).rstrip('%'))
  samples.append(d)
telemetry=pd.DataFrame(samples);telemetry.to_csv(O/'gpu-telemetry.csv',index=False)
agent_file=trace_file.with_name(trace_file.name.replace('_kernel_trace.csv','_agent_info.csv'));agent=pd.read_csv(agent_file);agent.to_csv(O/'agent-info.csv',index=False)
summary=dict(status='PASS',profile_job=s['job'],memory_job=m['job'],occupancy_job=occ['job'],
 source_fingerprint=json.loads((R/'request.json').read_text())['source_fingerprint'],binary_sha256=json.loads((R/'request.json').read_text())['binary_sha256'],
 sample_steps=512,counter_occupancy_steps=128,macroparticles=131072,first_profile_workload_s=s['workload_wall_s'],extra_memory_workload_s=m['workload_s'],extra_occupancy_workload_s=occ['workload_s'],
 steady_window_s=span/1e9,steady_dispatches=len(w),steady_kernel_busy_s=busy/1e9,steady_kernel_busy_percent=100*busy/span,
 GPU_capacity_bytes=int(telemetry.total_bytes.max()),observed_peak_used_bytes=int(telemetry.used_bytes.max()),
 telemetry_phase_summary=telemetry.groupby('phase')[['used_bytes','gpu_use_percent']].agg(['min','median','max']).to_json(),
 beam_validation=validation,device_selection=selection,
 caveats=['Kernel busy fraction is measured in an instrumented trace after 100 steps; it is not unprofiled GPU utilization.','Profiler counter samples serialize/replay selected dispatches; compare metadata and ratios, not raw end-to-end speedup.','Private scratch can hold addressable local arrays and spills; size alone does not prove register spilling.','Coarse owned-GPU telemetry includes the sampler context and may miss short allocation peaks.','Very short samples do not validate full-turn RF/tunes; preceding 10-turn run provides that validation.'])
(O/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
# Preserve installed metric definitions used for occupancy and byte conversions.
text=(R/'results-24158121/available-metrics.log').read_text();blocks=re.split(r'(?=gpu-agent\d+:\t)',text)
(O/'metric-definitions.txt').write_text('\n'.join(b for b in blocks if any(re.match(r'gpu-agent\d+:\t'+re.escape(n)+r'\n',b)for n in ['OccupancyPercent','FetchSize','WriteSize','FETCH_SIZE','WRITE_SIZE'])))
raw_sources += [single(trace_dir,'*kernel_stats.csv'),Path(m['telemetry'])/'telemetry.jsonl',Path(m['telemetry'])/'device-selection.json',R/'profile-state.json',R/'memory-state.json',R/'occupancy-state.json']
(O/'raw-references.json').write_text(json.dumps({str(p):dict(sha256=sha(p),bytes=p.stat().st_size)for p in raw_sources},indent=2)+'\n')
files=[p for p in O.iterdir()if p.is_file()and p.name!='SHA256SUMS'];(O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.name)for p in sorted(files)))
print('SUMMARY='+json.dumps(summary),flush=True)
print('REGISTERS\n'+reg.to_string(),flush=True)
print('OCCUPANCY\n'+wide.groupby('kokkos_label')[['OccupancyPercent','FetchSize','WriteSize','HBM_read_GB_s','HBM_write_GB_s']].median().to_string(),flush=True)
