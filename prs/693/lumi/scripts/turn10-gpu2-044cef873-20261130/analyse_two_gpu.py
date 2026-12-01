"""Full-record identical-NAFF MPI scaling comparison; pair by physical input row."""
from pathlib import Path
import os,sys,json,time,hashlib,gc,shutil,traceback,importlib.metadata as metadata
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
import analyze_naff_full10 as naff
from tune_analysis import load_stations,reference_functions
from analyze_rf_production import verify_run,longitudinal_checks
from read_timing import read_run_timing
R=Path(__file__).resolve().parent;B=R/'reference-10turn';O=R/'analysis/results/two-gpu-naff';O.mkdir(parents=True,exist_ok=True)
Q0=np.array([3.2331550674403444,2.813216350386136]);sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
statefile=R/'analysis/two-gpu-naff-state.json';rawrefs={}
def ref(p):
 p=Path(p);rawrefs[str(p)]=dict(bytes=p.stat().st_size,sha256=sha(p));return p

def final(path):
 with h5py.File(path,'r')as f:
  g=f[max(f,key=lambda k:int(k.split('#')[-1]))];ids=g['id'][:];idx=np.argsort(ids);assert np.array_equal(ids[idx],np.arange(131072));a=np.column_stack([g[k][:][idx]for k in ['x','y','z','px','py','pz']]);assert np.isfinite(a).all();return a,float(np.ravel(g.attrs['TIME'])[0])

def figure(e,new,one,hulls,paper):
 fig,axes=plt.subplots(1,2,figsize=(11.4,4.7),layout='constrained');slices=[]
 for label,data,color,style in [('OPALX, 2 GPUs',new,'#247f83','-'),('OPALX, 1 GPU',one,'#526b8a','--')]:
  rows=[]
  for lo,hi in zip(np.linspace(-6,6,49)[:-1],np.linspace(-6,6,49)[1:]):
   v=dict(build=label,s_center_m=(lo+hi)/2)
   for axis in ['x','y']:
    q=data.loc[(data.s_initial_m>=lo)&(data.s_initial_m<hi)&data['valid_'+axis],'Q'+axis];v['Q'+axis+'_min']=float(q.min());v['accepted_'+axis]=len(q)
   rows.append(v)
  f=pd.DataFrame(rows);slices.append(f);axes[0].plot(f.s_center_m,f.Qx_min,style,color=color,label=label)
 axes[0].plot([0],[paper+3.233],'o',color='#c78017',label='Zhou PIC core');axes[0].set(xlabel='Initial longitudinal position s [m]',ylabel=r'$Q_x$',title='Maximum depression by longitudinal slice');axes[0].legend(frameon=False,fontsize=8)
 good=new.loc[new.valid_x&new.valid_y];h=axes[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
 points=one.loc[one.valid_x&one.valid_y,['Qx','Qy']].to_numpy();ring=points[ConvexHull(points).vertices];ring=np.vstack([ring,ring[0]]);axes[1].plot(ring[:,0],ring[:,1],color='#526b8a',lw=1.2,label='OPALX, 1 GPU hull')
 ring=hulls.loc[hulls.emittance.eq(e)].sort_values('vertex')[['Qx','Qy']].to_numpy();ring=np.vstack([ring,ring[0]]);axes[1].plot(ring[:,0],ring[:,1],'--',color='#b02091',label='Zhou visible hull (approx.)');axes[1].plot(*Q0,'o',mfc='none',mec='blue',ms=9,mew=1.5,label='Bare reference tune');axes[1].set(xlabel=r'$Q_x$',ylabel=r'$Q_y$',title='OPALX, 2 GPUs: KV tune footprint');axes[1].legend(loc='upper left',fontsize=7,frameon=True,framealpha=.85);fig.colorbar(h,ax=axes[1],label='Particles per bin');fig.suptitle(r'%s $\pi$ mm mrad · full ten-turn NAFF · same executable'%e)
 for ext in ['png','pdf']:fig.savefig(O/('two-gpu-footprint-%s.%s'%(e,ext)),dpi=240)
 pd.concat(slices).to_csv(O/('longitudinal-tune-slices-%s.csv'%e),index=False);plt.close(fig)

def analyse(e,job,request,baseline,functions,p0,hulls):
 folder=O/('emittance-%s'%e);folder.mkdir(exist_ok=True);run,case,labels,stats,tm=verify_run(R,request,dict(emittance=e,job=job));timing=read_run_timing(run);assert timing['ranks']==2
 byrow=labels.sort_values('source_row');assert np.array_equal(byrow.source_row,np.arange(131072));assert np.array_equal(byrow.id,2*(byrow.source_row%65536)+byrow.source_row//65536)
 oldrow=next(v for v in baseline['comparison']if v['emittance']==e);onefile=ref(B/('analysis/results/naff-comparison/emittance-%s/particle-tunes.csv.gz'%e));one=pd.read_csv(onefile);assert np.array_equal(one.id,one.source_row);assert np.array_equal(one.reference_id,2*(one.source_row%65536)+one.source_row//65536)
 raw,counts=load_stations(run);fitted=naff.fit_all_naff(raw,functions,p0).merge(labels,on='id',validate='one_to_one');assert len(fitted)==131072 and fitted.s_initial_m.notna().all();events=list(naff.CURRENT['events']);serial=list(naff.CURRENT['serial_checks']);del raw;gc.collect()
 pairs=fitted.merge(one,on='source_row',suffixes=('_two_gpu','_one_gpu'),validate='one_to_one');assert len(pairs)==131072 and np.array_equal(pairs.id_two_gpu,pairs.reference_id);assert np.max(abs(pairs.s_initial_m_two_gpu-pairs.s_initial_m_one_gpu))<1e-12
 oldrun=B/('emittance-%s/outputs/prod-%s'%(e,oldrow['job']));a,at=final(oldrun/'benchmark.h5');b,bt=final(run/'benchmark.h5');assert at==bt==tm;b=b[byrow.id.to_numpy(dtype=int)]
 beam=[]
 for i,k in enumerate(['x','y','z','px','py','pz']):
  scale=np.std(a[:,i]);delta=b[:,i]-a[:,i];beam.append(dict(coordinate=k,reference_spread=float(scale),spread_relative_change=float(np.std(b[:,i])/scale-1),rms_delta_over_spread=float(np.sqrt(np.mean(delta*delta))/scale),max_abs_delta=float(abs(delta).max())))
 pd.DataFrame(beam).to_csv(folder/'final-particle-comparison.csv',index=False)
 row=dict(emittance=e,job=job,macroparticles=131072,nominal_turns=timing['nominal_turns'],one_gpu_s_per_turn=oldrow['new_RF_wall_s_per_turn'],two_gpu_s_per_turn=timing['wall_s_per_turn'],paper_delta_Qx=oldrow['paper_delta_Qx'],paper_delta_Qy_visible_hull_approx=oldrow['paper_delta_Qy_visible_hull_approx']);row['runtime_increase_percent']=100*(row['two_gpu_s_per_turn']/row['one_gpu_s_per_turn']-1);row['parallel_speedup']=row['one_gpu_s_per_turn']/row['two_gpu_s_per_turn'];row['parallel_efficiency']=row['parallel_speedup']/2
 extrema={};paired=[]
 for axis,q0 in zip(['x','y'],Q0):
  q='Q'+axis;valid='valid_'+axis;core=abs(fitted.s_initial_m)<.15;accepted=fitted.loc[core&fitted[valid]];assert len(accepted)>100;win=accepted.loc[accepted[q].idxmin()];oldmin=float(one.loc[(abs(one.s_initial_m)<.15)&one[valid],q].min()-q0);assert abs(oldmin-oldrow['new_RF_delta_'+q])<1e-14
  row['one_gpu_delta_'+q]=oldmin;row['two_gpu_delta_'+q]=float(win[q]-q0);row['change_delta_'+q]=row['two_gpu_delta_'+q]-oldmin
  common=pairs[valid+'_two_gpu']&pairs[valid+'_one_gpu'];delta=abs(pairs.loc[common,q+'_two_gpu']-pairs.loc[common,q+'_one_gpu']);paired.append(dict(axis=axis,common_particles=int(common.sum()),common_core=int((common&(abs(pairs.s_initial_m_two_gpu)<.15)).sum()),accepted_gained=int((pairs[valid+'_two_gpu']&~pairs[valid+'_one_gpu']).sum()),accepted_lost=int((~pairs[valid+'_two_gpu']&pairs[valid+'_one_gpu']).sum()),paired_p95_abs=float(delta.quantile(.95)),paired_max_abs=float(delta.max()),changed_record_counts=int((pairs.n_crossings_two_gpu!=pairs.n_crossings_one_gpu).sum())))
  extrema[axis]=dict(native_id=int(win.id),source_row=int(win.source_row),Q=float(win[q]),delta_Q=float(win[q]-q0),coherence=float(win['coherence_'+axis]),phase_Q=float(win['phase_'+q]),n_samples=int(win.n_crossings),accepted_core=len(accepted))
 longitudinal=longitudinal_checks(run,case,labels,folder,e);fitted.to_csv(folder/'particle-tunes.csv.gz',index=False);pairs.to_csv(folder/'paired-particle-tunes.csv.gz',index=False);pd.DataFrame(paired).to_csv(folder/'paired-tune-comparison.csv',index=False)
 for n in ['timing.dat','case.json','benchmark.in']:shutil.copyfile(run/n,folder/('native-'+n))
 diag=dict(status='PASS',emittance=e,job=job,final_particles=131072,final_time_s=tm,statistics_records=len(stats),station_crossings=counts,record_count_histogram={str(n):int((fitted.n_crossings==n).sum())for n in sorted(fitted.n_crossings.unique())},extremes=extrema,paired_comparison=paired,final_particle_comparison=beam,timing=timing,longitudinal=longitudinal,events=events,serial_worker_checks=serial)
 (folder/'diagnostics.json').write_text(json.dumps(diag,indent=2)+'\n');figure(e,fitted,one,hulls,row['paper_delta_Qx'])
 for root in [run,oldrun]:
  for n in ['benchmark.h5','benchmark.stat','timing.dat','run.log','slurm-job.txt','modules.txt','profiling-environment.txt']:ref(root/n)
 for n in [*['station-%d.h5'%i for i in range(8)],'rf-gap-0.h5','rf-gap-1.h5']:ref(run/n)
 print('CASE_PASS='+json.dumps(row),flush=True);return row,diag

def main():
 start=time.monotonic();request=json.loads((R/'baseline-request.json').read_text());baseline=json.loads(ref(B/'analysis/results/naff-comparison/comparison-summary.json').read_text());assert baseline['status']=='PASS';assert request['binary_sha256']==baseline['new_binary_sha256']==sha(request['executable']);parent=json.loads((B/'baseline-request.json').read_text());assert request['inputs']==parent['inputs']
 for n,h in request['inputs'].items():assert sha(R/n)==h,n
 helpers={p.name:sha(p)for p in (R/'postprocess-helpers').glob('*.py')}
 for n,h in helpers.items():assert sha(B/'postprocess-helpers'/n)==h,n
 lib=Path(naff.nafflib.__file__).parent.parent
 for n,h in baseline['dba_library_sha256'].items():assert sha(lib/n)==h,n
 assert metadata.version('nafflib')=='2.1.1'
 report=dict(status='RUNNING',analysis_job=os.getenv('SLURM_JOB_ID'),comparison=[],diagnostics=[],method=baseline['method'],window=baseline['window'],bare_tunes=Q0.tolist(),id_mapping='Two-rank native IDs follow immutable NPZ labels; one-rank native ID is source_row. All paired comparisons use source_row.',binary_sha256=request['binary_sha256'],source_fingerprint=request['source_fingerprint'],helpers_sha256=helpers,dba_library_sha256=baseline['dba_library_sha256'],dependencies={n:metadata.version(n)for n in ['numpy','numba','llvmlite','nafflib','scipy','pandas','h5py','matplotlib']},script_sha256=sha(__file__))
 statefile.write_text(json.dumps(report,indent=2)+'\n');plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'ps.fonttype':42})
 try:
  with ProcessPoolExecutor(max_workers=int(os.getenv('NAFF_WORKERS','6')))as pool:
   naff.POOL=pool;report['sanity']=naff.sanity();functions,p0,orbit=reference_functions();assert np.max(abs(np.array(orbit['tunes'])-Q0))<1e-7;hulls=pd.read_csv(ref(B/'reference/zhou-fig6-digitized-hulls.csv'))
   for job in request['production']:
    row,diag=analyse(job['emittance'],job['job'],request,baseline,functions,p0,hulls);report['comparison'].append(row);report['diagnostics'].append(diag);(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');statefile.write_text(json.dumps(dict(status='RUNNING',cases_complete=len(report['comparison']),analysis_job=report['analysis_job']),indent=2)+'\n')
  report.update(status='PASS',analysis_wall_s=time.monotonic()-start);(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');pd.DataFrame(report['comparison']).to_csv(O/'tune-and-runtime-comparison.csv',index=False);(O/'raw-references.json').write_text(json.dumps(rawrefs,indent=2)+'\n');shutil.copyfile(__file__,O/'analyse_two_gpu.py')
  files=sorted(p for p in O.rglob('*')if p.is_file()and p.name!='SHA256SUMS');(O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(O))for p in files));statefile.write_text(json.dumps(dict(status='PASS',analysis_job=report['analysis_job'],cases_complete=3,analysis_wall_s=report['analysis_wall_s']),indent=2)+'\n');s=json.loads((R/'pipeline-state.json').read_text());s.update(status='COMPLETE',production_validation='PASS',analysis_status='PASS');s.setdefault('gates',{})['naff_two_gpu']=report['analysis_job'];(R/'pipeline-state.json').write_text(json.dumps(s,indent=2)+'\n');print('ALL_THREE_PASS',flush=True)
 except Exception:
  report.update(status='FAIL',traceback=traceback.format_exc());(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');statefile.write_text(json.dumps(dict(status='FAIL',traceback=report['traceback']),indent=2)+'\n');raise
if __name__=='__main__':main()
