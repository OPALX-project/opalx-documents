"""Full available 100-turn DBA NAFF; ordered station data, physical source-row labels."""
from pathlib import Path
import os,sys,json,time,hashlib,gc,shutil,traceback,inspect,importlib.metadata as metadata
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
import analyze_naff_full10 as naff
import analyze_rf_production as rf
from tune_analysis import load_stations,reference_functions
from read_timing import read_run_timing

W=Path(__file__).resolve().parent
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130')
B=R/'reference-10turn'
O=W/'results';O.mkdir(exist_ok=True)
Q0=np.array([3.2331550674403444,2.813216350386136])
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
STATE=W/'state.json';refs={}

def ref(path):
 p=Path(path);refs[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p));return p

def clone(function, replacements):
 s=inspect.getsource(function)
 for old,new in replacements:
  assert old in s,(function.__name__,old);s=s.replace(old,new)
 namespace=function.__globals__.copy();exec(compile(s,str(W/('adapted-'+function.__name__+'.py')),'exec'),namespace)
 (W/('adapted-'+function.__name__+'.py')).write_text(s)
 return namespace[function.__name__]

# Only duration validation and the established one-rank identity mapping change.
verify=clone(rf.verify_run,[("case['max_steps']==182825 ","case['max_steps']==1828250 "),
 ("    with h5py.File(str(run/'benchmark.h5'),'r') as f:",
  "    labels['reference_id']=labels.id\n    labels['id']=labels.source_row\n    assert np.array_equal(np.sort(labels.id),np.arange(131072))\n    with h5py.File(str(run/'benchmark.h5'),'r') as f:")])
long99=clone(rf.longitudinal_checks,[("reference_turn==9","reference_turn==99"),("9*T","99*T"),
 ("turn9","turn99"),("turn 9","turn 99"),("cycle==8","cycle==98"),
 ("reference_cycle=8","reference_cycle=98"),("common_reference_turn=9","common_reference_turn=99")])
# Retain the exact extraction/acceptance code. Replace the 10-turn-only count assertion.
fit=clone(naff.fit_all_naff,[("assert counts.min()>=79 and counts.max()<=81",
 "assert counts.min()>=WINDOW_COUNTS[0] and counts.max()<=WINDOW_COUNTS[1]"),
 ("assert direct==f[0]", "consistent=bool(direct==f[0] or(np.isnan(direct)and np.isnan(f[0])))\n                    np.savez_compressed(SERIAL_OUTPUT/('serial-check-%s-%s-%s.npz'%(int(ids[loc[0]]),axis,int(n))),id=np.array(int(ids[loc[0]])),axis=np.array(axis),signal=z[0],serial_frequency=np.array(direct),worker_frequency=np.array(f[0]))\n                    assert consistent,dict(id=int(ids[loc[0]]),axis=axis,serial=direct,worker=float(f[0]))"),
 ("serial_checks.append(dict(id=int(ids[loc[0]]),axis=axis,", "serial_checks.append(dict(finite=bool(np.isfinite(direct)),both_nan=bool(np.isnan(direct)and np.isnan(f[0])),exact_consistent=consistent,id=int(ids[loc[0]]),axis=axis,")])

def save_state(**fields):
 STATE.write_text(json.dumps(fields,indent=2)+'\n')

def bounds(raw,nominal):
 ids,c=np.unique(raw['id'],return_counts=True)
 assert np.array_equal(ids,np.arange(131072))
 lo,hi=int(c.min()),int(c.max())
 # Complete all available physical records, allowing fixed-time endpoint variation.
 assert lo>=int(8*nominal)-2 and hi<=int(8*nominal)+2,(nominal,lo,hi)
 return (lo,hi),{str(n):int((c==n).sum())for n in np.unique(c)}

def run_fit(raw,functions,p0,window,e):
 counts,hist=bounds(raw,100 if window=='full100'else 10)
 print('WINDOW_COUNTS='+json.dumps(dict(emittance=e,window=window,record_counts=hist)),flush=True)
 if window=='full100':
  ids,starts,c=np.unique(raw['id'],return_index=True,return_counts=True);mode=int(pd.Series(c).mode().iloc[0]);loc=np.flatnonzero(c==mode)[:512]
  x,y=naff.signals(raw[starts[loc,None]+np.arange(mode)],functions,p0)
  batches=[z-z.mean(axis=1,keepdims=True)for z in [x,y]]
  calibration=[]
  calibration_diagnostics=[]
  for repetition in range(2):
   tick=time.monotonic();pending=[]
   for axis,z in zip(['x','y'],batches):
    for first in range(0,len(z),86):pending.append((axis,first,z[first:first+86],naff.POOL.submit(naff.estimate_batch,z[first:first+86])))
   for axis,first,chunk,future in pending:
    values,events=future.result();bad=~np.isfinite(values);exception=any(v['type']=='exception'for v in events)
    affected=ids[loc[first:first+len(chunk)]]
    row=dict(repetition=repetition,axis=axis,first=first,finite=int((~bad).sum()),nonfinite=int(bad.sum()),events=events,ids_nonfinite=affected[bad].tolist())
    calibration_diagnostics.append(row)
    if bad.any() or exception:
     # Exact signals/identity for diagnosis; nonfinite returns are an existing
     # rejected-signal outcome. Unexpected API exceptions still stop analysis.
     select=bad if bad.any()else np.ones(len(chunk),dtype=bool)
     np.savez_compressed(O/('calibration-signals-%s-%s-%s-%s.npz'%(e,repetition,axis,first)),id=affected[select],source_row=affected[select],axis=np.array(axis),signal=chunk[select],frequency=values[select])
    (O/('calibration-diagnostics-%s.json'%e)).write_text(json.dumps(calibration_diagnostics,indent=2)+'\n')
    assert not exception,events
   calibration.append(time.monotonic()-tick)
  print('CALIBRATION='+json.dumps(dict(emittance=e,records=mode,particle_axes=2*len(loc),seconds=calibration,projected_fit_s_per_case=calibration[-1]*262144/(2*len(loc)),note='warm selected-sample fit throughput only; excludes IO, sorting, extraction, hashes, diagnostics and plots')),flush=True)
 fit.__globals__['WINDOW_COUNTS']=counts
 fit.__globals__['POOL']=naff.POOL
 serial_output=O/('emittance-%s'%e)/window;serial_output.mkdir(exist_ok=True)
 fit.__globals__['SERIAL_OUTPUT']=serial_output
 result=fit(raw,functions,p0)
 current=fit.__globals__['CURRENT']
 return result,dict(record_counts=hist,events=list(current['events']),serial_worker_checks=list(current['serial_checks']))

def extrema(data):
 out={}
 for axis,q0 in zip(['x','y'],Q0):
  good=data.loc[(abs(data.s_initial_m)<.15)&data['valid_'+axis]]
  assert len(good)>100,(axis,len(good))
  win=good.loc[good['Q'+axis].idxmin()]
  out[axis]=dict(Q=float(win['Q'+axis]),delta_Q=float(win['Q'+axis]-q0),id=int(win.id),source_row=int(win.source_row),
     samples=int(win.n_crossings),accepted_core=len(good),accepted_total=int(data['valid_'+axis].sum()),coherence=float(win['coherence_'+axis]),phase_Q=float(win['phase_Q'+axis]))
 return out

def plot(e,full,first,old,hulls,paper):
 fig,axes=plt.subplots(1,2,figsize=(11.7,4.8),layout='constrained');slices=[]
 for label,data,color,style in [('100-turn NAFF',full,'#247f83','-'),('First 10 of 100',first,'#b36c2f',':'),('Previous 10-turn run',old,'#526b8a','--')]:
  rows=[]
  for lo,hi in zip(np.linspace(-6,6,49)[:-1],np.linspace(-6,6,49)[1:]):
   v=dict(window=label,s_center_m=(lo+hi)/2)
   for axis in ['x','y']:
    q=data.loc[(data.s_initial_m>=lo)&(data.s_initial_m<hi)&data['valid_'+axis],'Q'+axis];v['Q'+axis+'_min']=float(q.min());v['accepted_'+axis]=len(q)
   rows.append(v)
  f=pd.DataFrame(rows);slices.append(f);axes[0].plot(f.s_center_m,f.Qx_min,style,color=color,label=label)
 axes[0].plot([0],[paper+3.233],'o',color='#c78017',label='Zhou PIC core');axes[0].set(xlabel='Initial longitudinal position s [m]',ylabel=r'$Q_x$',title='Maximum depression by initial slice');axes[0].legend(frameon=False,fontsize=8)
 good=full.loc[full.valid_x&full.valid_y];h=axes[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
 pts=old.loc[old.valid_x&old.valid_y,['Qx','Qy']].to_numpy();ring=pts[ConvexHull(pts).vertices];ring=np.vstack([ring,ring[0]]);axes[1].plot(ring[:,0],ring[:,1],color='#526b8a',lw=1.2,label='Previous 10-turn hull')
 ring=hulls.loc[hulls.emittance.eq(e)].sort_values('vertex')[['Qx','Qy']].to_numpy();ring=np.vstack([ring,ring[0]]);axes[1].plot(ring[:,0],ring[:,1],'--',color='#b02091',label='Zhou visible hull (approx.)');axes[1].plot(*Q0,'o',mfc='none',mec='blue',ms=9,mew=1.5,label='Bare reference tune');axes[1].set(xlabel=r'$Q_x$',ylabel=r'$Q_y$',title='Full 100-turn KV tune footprint');axes[1].legend(loc='upper left',fontsize=7,frameon=True,framealpha=.85);fig.colorbar(h,ax=axes[1],label='Particles per bin');fig.suptitle(r'%s $\pi$ mm mrad · full-window DBA/Laskar NAFF'%e)
 for ext in ['png','pdf']:fig.savefig(O/('naff100-footprint-%s.%s'%(e,ext)),dpi=240)
 pd.concat(slices).to_csv(O/('longitudinal-tune-slices-%s.csv'%e),index=False);plt.close(fig)

def analyse(job,request,baseline,functions,p0,hulls):
 e=job['emittance'];folder=O/('emittance-%s'%e);folder.mkdir(exist_ok=True)
 run,case,labels,stats,tm=verify(R,request,job);timing=read_run_timing(run)
 assert timing['ranks']==1
 byrow=labels.sort_values('source_row');assert np.array_equal(byrow.reference_id,2*(byrow.source_row%65536)+byrow.source_row//65536)
 oldrow=next(v for v in baseline['comparison']if v['emittance']==e)
 old=pd.read_csv(ref(B/('analysis/results/naff-comparison/emittance-%s/particle-tunes.csv.gz'%e)));assert np.array_equal(old.id,old.source_row)
 raw,crossings=load_stations(run);record_bounds,fullhist=bounds(raw,100)
 save_state(status='RUNNING',phase='records_validated',emittance=e,record_counts=fullhist,crossings=crossings,analysis_job=os.getenv('SLURM_JOB_ID'))
 oldcase=json.loads((B/('emittance-%s/outputs/prod-%s/case.json'%(e,oldrow['job']))).read_text());cutoff=oldcase['max_steps']*oldcase['dt_s']
 first_raw=raw[raw['time']<=cutoff]
 first,first_diag=run_fit(first_raw,functions,p0,'first10',e);del first_raw;gc.collect()
 first=first.merge(labels,on='id',validate='one_to_one');first_ext=extrema(first)
 first.to_csv(folder/'particle-tunes-first10.csv.gz',index=False)
 (folder/'first10-diagnostics.json').write_text(json.dumps(first_diag,indent=2)+'\n')
 save_state(status='RUNNING',phase='first10_fitted',emittance=e,extremes=first_ext,full_record_counts=fullhist,analysis_job=os.getenv('SLURM_JOB_ID'))
 full,full_diag=run_fit(raw,functions,p0,'full100',e);del raw;gc.collect()
 full=full.merge(labels,on='id',validate='one_to_one');full_ext=extrema(full)
 full.to_csv(folder/'particle-tunes-full100.csv.gz',index=False)
 (folder/'full100-diagnostics.json').write_text(json.dumps(dict(extremes=full_ext,fit=full_diag),indent=2)+'\n')
 for axis in ['x','y']:
  bad=~np.isfinite(full['Q'+axis]);full_diag.setdefault('nonfinite',{})[axis]=dict(total=int(bad.sum()),core=int((bad&(abs(full.s_initial_m)<.15)).sum()),ids=full.loc[bad,'id'].astype(int).tolist())
  full_diag.setdefault('acceptance',{})[axis]=dict(total=int(full['valid_'+axis].sum()),core=int((full['valid_'+axis]&(abs(full.s_initial_m)<.15)).sum()))
 (folder/'full100-diagnostics.json').write_text(json.dumps(dict(extremes=full_ext,fit=full_diag),indent=2)+'\n')
 pair=first.merge(old,on='source_row',suffixes=('_prefix','_previous'),validate='one_to_one');assert len(pair)==131072 and np.max(abs(pair.s_initial_m_prefix-pair.s_initial_m_previous))<1e-12
 comparisons=[]
 for axis,q0 in zip(['x','y'],Q0):
  common=pair['valid_'+axis+'_prefix']&pair['valid_'+axis+'_previous'];delta=abs(pair.loc[common,'Q'+axis+'_prefix']-pair.loc[common,'Q'+axis+'_previous'])
  comparisons.append(dict(axis=axis,common=int(common.sum()),p95_abs=float(delta.quantile(.95)),max_abs=float(delta.max()),accepted_gained=int((pair['valid_'+axis+'_prefix']&~pair['valid_'+axis+'_previous']).sum()),accepted_lost=int((~pair['valid_'+axis+'_prefix']&pair['valid_'+axis+'_previous']).sum())))
 # Keep already fitted spectra and all rejection counts if a long-term beam
 # diagnostic fails. Such a failure remains explicit and never relaxes gates.
 try:
  longitudinal=long99(run,case,labels,folder,e);longitudinal['status']='PASS'
 except Exception as exc:
  context={};tb=exc.__traceback__
  while tb:
   if tb.tb_frame.f_code.co_name=='longitudinal_checks':
    local=tb.tb_frame.f_locals
    if 'm'in local:context['moments']=local['m']
    if 'gaps'in local:context['rf_gaps_completed']=local['gaps']
    for key in ['voltage','sigma','mean']:
     if key in local:context[key]=float(local[key])
   tb=tb.tb_next
  longitudinal=dict(status='FAIL',error=repr(exc),traceback=traceback.format_exc(),tolerances=rf.TOLERANCES,**context)
 (folder/'longitudinal-diagnostic.json').write_text(json.dumps(longitudinal,indent=2)+'\n')
 full.to_csv(folder/'particle-tunes-full100.csv.gz',index=False);first.to_csv(folder/'particle-tunes-first10.csv.gz',index=False);pd.DataFrame(comparisons).to_csv(folder/'first10-vs-previous.csv',index=False)
 row=dict(emittance=e,job=job,particles=131072,steps=case['max_steps'],full_turns=timing['nominal_turns'],wall_s_per_turn=timing['wall_s_per_turn'],previous10_wall_s_per_turn=oldrow['new_RF_wall_s_per_turn'],paper_delta_Qx=oldrow['paper_delta_Qx'],paper_delta_Qy_visible_hull_approx=oldrow['paper_delta_Qy_visible_hull_approx'],physics_status=longitudinal['status'])
 for axis in ['x','y']:
  row['full100_delta_Q'+axis]=full_ext[axis]['delta_Q'];row['first10_delta_Q'+axis]=first_ext[axis]['delta_Q'];row['previous10_delta_Q'+axis]=oldrow['new_RF_delta_Q'+axis]
  row['full100_change_from_previous10_Q'+axis]=row['full100_delta_Q'+axis]-row['previous10_delta_Q'+axis]
 info=dict(status='PASS'if longitudinal['status']=='PASS'else'FIT_PASS_PHYSICS_FAIL',emittance=e,final_particles=131072,final_time_s=tm,statistics_records=len(stats),station_crossings=crossings,full100=full_diag,first10=first_diag,full100_extremes=full_ext,first10_extremes=first_ext,first10_vs_previous=comparisons,longitudinal=longitudinal,timing=timing)
 (folder/'diagnostics.json').write_text(json.dumps(info,indent=2)+'\n');plot(e,full,first,old,hulls,row['paper_delta_Qx'])
 for n in ['benchmark.h5','benchmark.stat','timing.dat','case.json','benchmark.in',*['station-%s.h5'%i for i in range(8)],'rf-gap-0.h5','rf-gap-1.h5']:ref(run/n)
 print('CASE_PASS='+json.dumps(row),flush=True);return row,info

def main():
 start=time.monotonic();request=json.loads((R/'baseline-request.json').read_text());baseline=json.loads(ref(B/'analysis/results/naff-comparison/comparison-summary.json').read_text());assert baseline['status']=='PASS'
 assert request['binary_sha256']==baseline['new_binary_sha256']==sha(request['executable'])
 for n,h in request['inputs'].items():assert sha(R/n)==h,n
 parent=json.loads((B/'baseline-request.json').read_text())
 for n,h in request['inputs'].items():
  if n.endswith(('-prod.in','-prod.json')):continue
  assert parent['inputs'][n]==h,n
 helpers={p.name:sha(p)for p in (R/'postprocess-helpers').glob('*.py')}
 for n,h in helpers.items():assert sha(B/'postprocess-helpers'/n)==h,n
 lib=Path(naff.nafflib.__file__).parent.parent
 for n,h in baseline['dba_library_sha256'].items():assert sha(lib/n)==h,n
 assert metadata.version('nafflib')=='2.1.1'
 report=dict(status='RUNNING',analysis_job=os.getenv('SLURM_JOB_ID'),comparison=[],diagnostics=[],method=baseline['method'],window='Full available ordered100-turn station record, skip0, no padding/truncation; separate time-matched first10 prefix',bare_tunes=Q0.tolist(),id_mapping='oneGPU native id=source_row; immutable legacy NPZ id retained as reference_id',binary_sha256=request['binary_sha256'],source_fingerprint=request['source_fingerprint'],helpers_sha256=helpers,dba_library_sha256=baseline['dba_library_sha256'],dependencies={n:metadata.version(n)for n in ['numpy','numba','llvmlite','nafflib','scipy','pandas','h5py','matplotlib']},script_sha256=sha(__file__))
 try:
  with ProcessPoolExecutor(max_workers=int(os.getenv('NAFF_WORKERS','6')))as pool:
   naff.POOL=pool;report['sanity']=naff.sanity();functions,p0,orbit=reference_functions();assert np.max(abs(np.array(orbit['tunes'])-Q0))<1e-7;hulls=pd.read_csv(ref(B/'reference/zhou-fig6-digitized-hulls.csv'))
   report['full100_synthetic']=[]
   for n in [799,800,801]:
    z=np.exp(-2j*np.pi*2.731*np.arange(n)/8+.4j);z-=z.mean();q=-8*float(naff.nafflib.tune(z,window_order=2,window_type='hann'));assert abs(q-2.731)<1e-5;report['full100_synthetic'].append(dict(n=n,Q=q))
   for job in request['production']:
    row,info=analyse(job,request,baseline,functions,p0,hulls);report['comparison'].append(row);report['diagnostics'].append(info);(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
  physics_ok=all(row['physics_status']=='PASS'for row in report['comparison']);report.update(status='PASS'if physics_ok else'COMPLETE_WITH_PHYSICS_FAILURES',fit_status='PASS',physics_status='PASS'if physics_ok else'FAIL',analysis_wall_s=time.monotonic()-start);(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');pd.DataFrame(report['comparison']).to_csv(O/'tune-and-runtime-comparison.csv',index=False);(O/'raw-references.json').write_text(json.dumps(refs,indent=2)+'\n');shutil.copyfile(__file__,O/'analyse_100turn.py')
  files=sorted(p for p in O.rglob('*')if p.is_file()and p.name!='SHA256SUMS');(O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(O))for p in files));save_state(status=report['status'],fit_status='PASS',physics_status=report['physics_status'],analysis_job=report['analysis_job'],cases_complete=3,analysis_wall_s=report['analysis_wall_s']);print('ALL_THREE_FITS_COMPLETE',flush=True)
 except Exception:
  report.update(status='FAIL',traceback=traceback.format_exc());(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');save_state(status='FAIL',traceback=report['traceback']);raise

if __name__=='__main__':main()
