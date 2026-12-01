"""Reduce paired native timing, hardware counters and beam states beside raw data."""
from pathlib import Path
import json,hashlib,re,tarfile
import numpy as np
import pandas as pd
import h5py
R=Path(__file__).resolve().parent;O=R/'analysis';O.mkdir(exist_ok=True)
s=json.loads((R/'profile-state.json').read_text());assert s['status']=='PASS';phases={p['name']:p for p in s['phases']};raw=[]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
request=json.loads((R/'request.json').read_text())
for n,h in request['inputs'].items():assert sha(R/n)==h,n
for n,h in request['binaries'].items():assert sha(R/'bin'/n)==h,n

def single(folder,pattern):
 p=list(Path(folder).rglob(pattern));assert len(p)==1,(folder,pattern,len(p));return p[0]
def timings(p):
 rows=[];native=Path(p['folder'])/'timing.dat';raw.append(native)
 for line in native.read_text().splitlines():
  match=re.match(r'^(.*?)\.+\s+(\d+)\s+(.+)$',line.strip())
  if not match:continue
  values=[float(x)for x in match[3].split()]
  if len(values)!=3:continue
  assert np.isfinite(values).all() and int(match[2])==1
  rows.append(dict(phase=p['name'],which=p['which'],timer=match[1].strip(),wall_max_s=values[0],process_wall_s=p['wall_s']))
 assert rows
 assert not any(x['timer'].startswith(('Ext ','Trk ','Psn ','Probe ','Plan ','Apt ','Out ','Ref '))for x in rows)
 return rows
native=pd.DataFrame([r for p in s['phases']if p['name'].startswith('clean-')for r in timings(p)]);native.to_csv(O/'native-timers.csv',index=False)
clean=pd.DataFrame([dict(phase=p['name'],which=p['which'],process_wall_s=p['wall_s'])for p in s['phases']if p['name'].startswith('clean-')]);clean.to_csv(O/'clean-runs.csv',index=False)
native_summary=native.groupby(['which','timer']).wall_max_s.agg(['count','min','median','max']).reset_index();native_summary.to_csv(O/'native-timing-summary.csv',index=False)

def label(n):
 if 'Enge::functionHost'in n:return 'Enge'
 if 'CoordinateSystemTrafo::rotateBunchTo'in n:return 'Frame rotation'
 if 'CoordinateSystemTrafo::transformBunchTo'in n:return 'Frame translation'
 if 'ParallelTracker::forEachElementInBunchFrame'in n:return 'Candidate scan'
 if 'FieldEvaluator::evaluate'in n:
  m=re.search(r'FieldEvaluator::evaluate.*?\{lambda[^}]*#(\d+)\}',n);assert m,n
  return {'1':'FFA coordinates','2':'FFA phi','3':'FFA field'}[m[1]]
 raise ValueError(n)
counters=[]
for which in ['baseline','candidate']:
 p=single(Path(phases['counter-'+which]['folder'])/'hardware','*counter_collection.csv');raw.append(p)
 v=pd.read_csv(p);v['which']=which;v['label']=v.Kernel_Name.map(label);v['duration_us']=(v.End_Timestamp-v.Start_Timestamp)/1000;counters.append(v)
counters=pd.concat(counters,ignore_index=True);counters.to_csv(O/'counter-samples.csv',index=False)
resources=counters.groupby(['which','label']).agg(VGPR=('VGPR_Count','max'),SGPR=('SGPR_Count','max'),scratch_bytes=('Scratch_Size','max'),workgroup=('Workgroup_Size','max'),grid=('Grid_Size','max'));resources.to_csv(O/'resources.csv')
wide=counters.pivot_table(index=['which','label','Dispatch_Id','duration_us'],columns='Counter_Name',values='Counter_Value',aggfunc='first').reset_index()
assert {'OccupancyPercent','FetchSize','WriteSize'}<=set(wide)
assert np.isfinite(wide[['OccupancyPercent','FetchSize','WriteSize','duration_us']].to_numpy()).all() and wide.duration_us.gt(0).all()
wide['read_MiB']=wide.FetchSize/1024;wide['write_MiB']=wide.WriteSize/1024;wide['traffic_MiB']=wide.read_MiB+wide.write_MiB;wide.to_csv(O/'dispatch-metrics.csv',index=False)
metric_summary=wide.groupby(['which','label'])[['duration_us','OccupancyPercent','read_MiB','write_MiB','traffic_MiB']].median().join(resources);metric_summary.to_csv(O/'kernel-comparison.csv')

def particles(p):
 file=Path(p['folder'])/'benchmark.h5';raw.append(file)
 with h5py.File(file,'r')as f:
  g=f[max(f,key=lambda k:int(k.split('#')[-1]))];ids=g['id'][:];idx=np.argsort(ids);assert np.array_equal(ids[idx],np.arange(131072)),p['name']
  a=np.column_stack([g[k][:][idx]for k in ['x','y','z','px','py','pz']]);assert np.isfinite(a).all(),p['name']
  tm=float(np.ravel(g.attrs['TIME'])[0]);assert abs(tm-p['steps']*2e-11)<2e-13
 return a,tm

def statistics(p):
 file=Path(p['folder'])/'benchmark.stat';raw.append(file);text=file.read_text();cols=re.findall(r'&column\s+(.*?)&end',text,re.S)
 names=[re.search(r'name\s*=\s*([^,\s]+)',c)[1].strip('"')for c in cols];end=re.search(r'&data\s+.*?&end',text,re.S).end();rows=[]
 for line in text[end:].strip().splitlines():
  fields=line.split()
  if len(fields)==len(names):
   try:rows.append([float(v)for v in fields])
   except ValueError:pass
 frame=pd.DataFrame(rows,columns=names);assert len(frame)>0 and np.isfinite(frame.to_numpy()).all() and frame.numParticles.eq(131072).all();return frame
validation=[];statrows=[];partrows=[]
for steps,reference in [(512,'clean-baseline-1'),(128,'counter-baseline')]:
 a,tm=particles(phases[reference]);refstat=statistics(phases[reference]);scale=np.std(a,axis=0)
 for p in s['phases']:
  if p['steps']!=steps:continue
  b,bt=particles(p);assert bt==tm;stats=statistics(p);assert list(stats)==list(refstat) and len(stats)==len(refstat) and np.array_equal(stats.t.to_numpy(),refstat.t.to_numpy())
  spread=np.std(b,axis=0);rms=np.sqrt(np.mean((b-a)**2,axis=0));maxrms=float((rms/scale).max());maxspread=float(abs(spread/scale-1).max())
  validation.append(dict(phase=p['name'],reference=reference,steps=steps,particles=len(b),time_s=tm,max_spread_relative_change=maxspread,max_RMS_delta_over_spread=maxrms))
  for i,key in enumerate(['x','y','z','px','py','pz']):partrows.append(dict(phase=p['name'],coordinate=key,reference_spread=float(scale[i]),spread=float(spread[i]),spread_relative_change=float(spread[i]/scale[i]-1),rms_delta_over_spread=float(rms[i]/scale[i]),max_absolute_delta=float(abs(b[:,i]-a[:,i]).max())))
  for name in stats:
   delta=abs(stats[name].to_numpy()-refstat[name].to_numpy());denom=float(abs(refstat[name]).max());statrows.append(dict(phase=p['name'],metric=name,samples=len(stats),max_abs_delta=float(delta.max()),max_delta_over_reference_max=float(delta.max()/denom)if denom else None))
pd.DataFrame(validation).to_csv(O/'beam-validation.csv',index=False);pd.DataFrame(statrows).to_csv(O/'statistics-comparison.csv',index=False);pd.DataFrame(partrows).to_csv(O/'matched-particles.csv',index=False)
# Same 100-step warmup definition as the preceding baseline trace.
traces={};windows={}
for which in ['baseline','candidate']:
 tfile=single(Path(phases['trace-'+which]['folder'])/'hardware','*kernel_trace.csv');raw.append(tfile);t=pd.read_csv(tfile)
 c=t.loc[t.Kernel_Name.eq('Boris::spatialCandidates')].sort_values('Start_Timestamp');assert len(c)==512
 begin=int(c.iloc[100].Start_Timestamp);end=int(c.iloc[-1].End_Timestamp)
 w=t.loc[(t.Start_Timestamp<end)&(t.End_Timestamp>begin)].copy();w['duration_ns']=np.minimum(w.End_Timestamp,end)-np.maximum(w.Start_Timestamp,begin)
 tr=w.groupby('Kernel_Name').agg(calls=('duration_ns','size'),gpu_ns=('duration_ns','sum'),mean_ns=('duration_ns','mean'),private_bytes=('Private_Segment_Size','max'))
 tr['gpu_share_percent']=100*tr.gpu_ns/tr.gpu_ns.sum();tr.sort_values('gpu_ns',ascending=False).to_csv(O/('steady-kernels-'+which+'.csv'))
 traces[which]=tr;windows[which]=dict(window_s=(end-begin)/1e9,dispatches=len(w),gpu_kernel_s=tr.gpu_ns.sum()/1e9)
a=traces['baseline'];tr=traces['candidate']
tc=a[['calls','gpu_ns','mean_ns','private_bytes']].join(tr[['calls','gpu_ns','mean_ns','private_bytes']],lsuffix='_baseline',rsuffix='_candidate',how='outer')
tc['mean_time_change_percent']=100*(tc.mean_ns_candidate/tc.mean_ns_baseline-1);tc.to_csv(O/'trace-comparison.csv')
# Predeclared short-capture guards for physical agreement, separately from finiteness/retention.
assert max(x['max_RMS_delta_over_spread']for x in validation)<1e-6,validation
assert max(x['max_spread_relative_change']for x in validation)<1e-7,validation
summary=dict(status='PASS',job=s['job'],workload_wall_s=s['workload_wall_s'],request=request,build=json.loads((R/'build-validation.json').read_text()),beam_validation=validation,clean_wall_summary=clean.groupby('which').process_wall_s.agg(['min','median','max']).to_dict('index'),counter_sample_note='Selected dispatches 5–10 per compiled kernel, matching prior capture; these can occur before tracking warmup. Same-GPU comparisons use identical selection. Counter runtimes include replay/serialization.',trace_warmup_steps=100,trace_windows=windows,beam_guards=dict(max_RMS_delta_over_spread=1e-6,max_spread_relative_change=1e-7),limitations=['Short captures cannot validate new full-turn RF/tune behavior.','Both baseline and candidate traces and clean trials use the same allocated GPU. Profiling overhead prevents treating kernel shares as wall-time fractions.','Private scratch allocation does not establish register spilling; video-memory counters include cache/interface effects.','Two timings per executable characterize this short sample, not production uncertainty.'])
(O/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
flags=R/'build/src/CMakeFiles/opalx.dir/flags.make';assert '-O3'in flags.read_text() and '-DNDEBUG'in flags.read_text() and 'gfx90a'in flags.read_text();(O/'compiler-flags.txt').write_text(flags.read_text());raw.append(flags)
raw+=[R/'request.json',R/'source-provenance.json',R/'source-files.sha256',R/'build-validation.json',R/'profile-state.json']
(O/'raw-references.json').write_text(json.dumps({str(p):dict(sha256=sha(p),bytes=p.stat().st_size)for p in set(raw)},indent=2)+'\n')
small=[p for p in O.iterdir()if p.is_file()and p.name!='SHA256SUMS'];(O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.name)for p in sorted(small)))
with tarfile.open(str(R/'comparison-evidence.tar.gz'),'w:gz')as tar:
 for p in sorted(O.iterdir()):
  if p.is_file():tar.add(str(p),arcname='analysis/'+p.name)
 for n in ['request.json','source-provenance.json','source-files.sha256','build-validation.json','profile-state.json','jobs.json','workflow.sha256','inputs.sha256','overlay.json','before-sha256.json','local-test-results.json','dependency-provenance.json','dependency-requirements.json','verify_dependencies.py','configure.sh','build.sbatch','profile.sbatch','profile_runner.py','publish_build.py','analyse_remote.py','tests-recovery.sbatch','build.sbatch.original','publish_build.py.original','workflow.sha256.original']:
  tar.add(str(R/n),arcname=n)
 for p in sorted((R/'overlay').rglob('*')):
  if p.is_file():tar.add(str(p),arcname=str(p.relative_to(R)))
 for p in sorted((R/'build-validation').glob('*/run.log')):tar.add(str(p),arcname=str(p.relative_to(R)))
print('SUMMARY='+json.dumps(summary),flush=True);print(metric_summary.to_string(),flush=True);print('ARCHIVE_SHA256='+sha(R/'comparison-evidence.tar.gz'),flush=True)
