#!/usr/bin/env python3
"""Full-record, identical-NAFF comparison of new and previous RF trajectories."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from pathlib import Path
import sys,json,time,hashlib,shutil,traceback,importlib.metadata as metadata,importlib.util
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
import analyze_naff_full10 as naff
from tune_analysis import load_stations,reference_functions
from analyze_rf_production import verify_run,longitudinal_checks

ROOT=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/full10-044cef873-20261130')
ORIGINAL=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis')
OLD=ROOT/'reference/previous-rf-naff'
OUT=ROOT/'analysis/results/naff-comparison'
Q0=np.array([3.2331550674403444,2.813216350386136])
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
timing_spec=importlib.util.spec_from_file_location('baseline_native_timing',ROOT/'analysis/read_timing.py')
timing_module=importlib.util.module_from_spec(timing_spec);timing_spec.loader.exec_module(timing_module)
read_run_timing=timing_module.read_run_timing


def figure(e,new,old,paper,hulls):
    fig,axes=plt.subplots(1,2,figsize=(11.2,4.5),constrained_layout=True);profiles=[]
    for label,data,color,style in [('Optimized RF',new,'#2457a6','-'),('Original RF',old,'#666666','--')]:
        rows=[]
        for lo,hi in zip(np.linspace(-6,6,49)[:-1],np.linspace(-6,6,49)[1:]):
            row=dict(build=label,s_center_m=(lo+hi)/2)
            for axis in ['x','y']:
                q=data.loc[(data.s_initial_m>=lo)&(data.s_initial_m<hi)&data['valid_'+axis],'Q'+axis]
                row['Q'+axis+'_min']=q.min();row['accepted_'+axis]=len(q)
            rows.append(row)
        f=pd.DataFrame(rows);profiles.append(f);axes[0].plot(f.s_center_m,f.Qx_min,style,color=color,label=label)
    axes[0].plot([0],[paper],'o',color='#ed8c00',label='Zhou PIC core')
    axes[0].set(xlabel='Initial longitudinal position s [m]',ylabel=r'$Q_x$');axes[0].legend(frameon=False,fontsize=8)
    good=new.loc[new.valid_x&new.valid_y]
    h=axes[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
    oldpoints=old.loc[old.valid_x&old.valid_y,['Qx','Qy']].to_numpy();p=oldpoints[ConvexHull(oldpoints).vertices];p=np.vstack([p,p[0]])
    axes[1].plot(p[:,0],p[:,1],color='#666666',lw=1.2,label='Original RF accepted-point hull')
    merged=pd.read_csv(ROOT/('reference/merged-master-naff/emittance-%s/particle-tunes.csv.gz'%e))
    points=merged.loc[merged.valid_x&merged.valid_y,['Qx','Qy']].to_numpy();ring=points[ConvexHull(points).vertices];ring=np.vstack([ring,ring[0]])
    axes[1].plot(ring[:,0],ring[:,1],color='#b22222',lw=1.,label='Previous merged-master RF hull (2 GPUs)')
    p=hulls.loc[hulls.emittance==e].sort_values('vertex')[['Qx','Qy']].to_numpy();p=np.vstack([p,p[0]])
    axes[1].plot(p[:,0],p[:,1],'--',color='#d0008f',label='Zhou Fig. 6 visible hull (approx.)')
    axes[1].plot(*Q0,'o',mfc='none',mec='blue',mew=1.6,ms=9,label='Bare reference tune')
    axes[1].set(xlabel=r'$Q_x$',ylabel=r'$Q_y$',title='New RF footprint; same NAFF method')
    axes[1].legend(frameon=False,fontsize=7.5);fig.colorbar(h,ax=axes[1],label='New RF particles per bin')
    fig.suptitle(r'%s $\pi$ mm mrad: full ten-reference-turn RF records'%e)
    for ext in ['pdf','png']:fig.savefig(OUT/('rf-build-comparison-%s.%s'%(e,ext)))
    pd.concat(profiles).to_csv(OUT/('rf-build-slices-%s.csv'%e),index=False);plt.close(fig)


def analyze(e,job,request,functions,p0,oldreport):
    folder=OUT/('emittance-%s'%e);folder.mkdir(parents=True,exist_ok=True)
    run,case,labels,stats,final_time=verify_run(ROOT,request,dict(emittance=e,job=job))
    timing=read_run_timing(run)
    raw,station_counts=load_stations(run)
    fitted=naff.fit_all_naff(raw,functions,p0).merge(labels,on='id',how='left',validate='one_to_one')
    assert len(fitted)==131072 and fitted.s_initial_m.notna().all()
    oldfile=OLD/('rf/emittance-%s/particle-tunes.csv.gz'%e);old=pd.read_csv(oldfile)
    pairs=fitted.merge(old,on='id',suffixes=('_new','_previous'),validate='one_to_one')
    assert len(pairs)==131072 and np.array_equal(pairs.source_row_new,pairs.source_row_previous)
    assert np.max(abs(pairs.s_initial_m_new-pairs.s_initial_m_previous))<1e-12
    previous=next(v for v in oldreport['comparison']if v['emittance']==e)
    row=dict(emittance=e,job=job,macroparticles=131072,nominal_turns=timing['nominal_turns'],
        previous_RF_wall_s_per_turn=previous['RF_wall_s_per_turn'],new_RF_wall_s_per_turn=timing['wall_s_per_turn'],
        speedup=previous['RF_wall_s_per_turn']/timing['wall_s_per_turn'],
        runtime_change_percent=100*(timing['wall_s_per_turn']/previous['RF_wall_s_per_turn']-1),
        paper_delta_Qx=previous['paper_delta_Qx'],paper_delta_Qy_visible_hull_approx=previous['paper_delta_Qy_visible_hull_approx'])
    extrema={};comparisons=[];winners=[]
    core=abs(fitted.s_initial_m)<.15
    for axis,q0 in zip(['x','y'],Q0):
        q='Q'+axis;valid='valid_'+axis;accepted=fitted.loc[core&fitted[valid]];assert len(accepted)>100
        winner=accepted.loc[accepted[q].idxmin()];winners.append(int(winner.id))
        row['new_RF_delta_Q'+axis]=float(winner[q]-q0);row['previous_RF_delta_Q'+axis]=previous['RF_delta_Q'+axis]
        row['change_delta_Q'+axis]=row['new_RF_delta_Q'+axis]-row['previous_RF_delta_Q'+axis]
        extrema[axis]=dict(id=int(winner.id),Q=float(winner[q]),delta_Q=float(winner[q]-q0),
            coherence=float(winner['coherence_'+axis]),phase_Q=float(winner['phase_'+q]),accepted_core=len(accepted),n_samples=int(winner.n_crossings))
        common=pairs[valid+'_new']&pairs[valid+'_previous'];both=common&(abs(pairs.s_initial_m_new)<.15)
        delta=pairs.loc[common,q+'_new']-pairs.loc[common,q+'_previous']
        comparisons.append(dict(axis=axis,common_particles=int(common.sum()),common_core=int(both.sum()),
            paired_p95_abs=float(np.quantile(abs(delta),.95)),paired_max_abs=float(abs(delta).max()),
            gained=int((pairs[valid+'_new']&~pairs[valid+'_previous']).sum()),lost=int((~pairs[valid+'_new']&pairs[valid+'_previous']).sum()),
            common_core_new_delta_Q=float(pairs.loc[both,q+'_new'].min()-q0),common_core_previous_delta_Q=float(pairs.loc[both,q+'_previous'].min()-q0),
            changed_record_counts=int((pairs.n_crossings_new!=pairs.n_crossings_previous).sum())))
    trace=raw[np.isin(raw['id'],winners)];np.savez_compressed(folder/'extreme-traces.npz',**{k:trace[k]for k in trace.dtype.names})
    del raw,trace
    longitudinal=longitudinal_checks(run,case,labels,folder,e)
    fitted.to_csv(folder/'particle-tunes.csv.gz',index=False);pairs.to_csv(folder/'paired-particle-tunes.csv.gz',index=False)
    for name in ['timing.dat','case.json','benchmark.in']:shutil.copyfile(run/name,folder/('native-'+name))
    diagnostic=dict(status='PASS',emittance=e,job=job,run=str(run),minimum_particles=int(stats.numParticles.min()),final_particles=131072,
        final_time_s=final_time,station_crossings=station_counts,record_count_histogram={str(n):int((fitted.n_crossings==n).sum())for n in sorted(fitted.n_crossings.unique())},
        extremes=extrema,paired_comparison=comparisons,naff_events=naff.CURRENT['events'],serial_worker_checks=naff.CURRENT['serial_checks'],
        previous_particle_tunes_sha256=sha(oldfile),timing=timing,longitudinal=longitudinal)
    (folder/'diagnostics.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    hulls=pd.read_csv(ROOT/'reference/zhou-fig6-digitized-hulls.csv')
    figure(e,fitted,old,previous['paper_delta_Qx']+3.233,hulls)
    print('COMPARISON CASE PASS '+json.dumps(row),flush=True)
    return row,diagnostic


def add_merged_master(e,row,diagnostic):
    ref=ROOT/'reference/merged-master-naff'
    report=json.loads((ref/'comparison-summary.json').read_text());assert report['status']=='PASS'
    oldrow=next(x for x in report['comparison']if x['emittance']==e)
    old=pd.read_csv(ref/('emittance-%s/particle-tunes.csv.gz'%e))
    new=pd.read_csv(OUT/('emittance-%s/particle-tunes.csv.gz'%e))
    pairs=new.merge(old,on='id',suffixes=('_new','_baseline'),validate='one_to_one');assert len(pairs)==131072
    assert np.array_equal(pairs.source_row_new,pairs.source_row_baseline)
    row.update(new_gpus=1,previous_merged_master_gpus=2,
        previous_merged_master_job=oldrow['job'],
        previous_merged_master_wall_s_per_turn=oldrow['new_RF_wall_s_per_turn'],
        speedup_vs_merged_master_wall=oldrow['new_RF_wall_s_per_turn']/row['new_RF_wall_s_per_turn'])
    comparison=[]
    for axis in ['x','y']:
        q='Q'+axis;v='valid_'+axis
        row['previous_merged_master_delta_'+q]=oldrow['new_RF_delta_'+q]
        row['change_vs_merged_master_delta_'+q]=row['new_RF_delta_'+q]-oldrow['new_RF_delta_'+q]
        both=pairs[v+'_new']&pairs[v+'_baseline'];delta=pairs.loc[both,q+'_new']-pairs.loc[both,q+'_baseline']
        comparison.append(dict(axis=axis,common=int(both.sum()),p95_abs=float(abs(delta).quantile(.95)),maximum_abs=float(abs(delta).max()),
            accepted_gained=int((pairs[v+'_new']&~pairs[v+'_baseline']).sum()),accepted_lost=int((~pairs[v+'_new']&pairs[v+'_baseline']).sum()),
            record_counts_changed=int((pairs.n_crossings_new!=pairs.n_crossings_baseline).sum())))
    diagnostic['merged_master_comparison']=comparison
    diagnostic['merged_master_input_tune_file_sha256']=sha(ref/('emittance-%s/particle-tunes.csv.gz'%e))
    folder=OUT/('emittance-%s'%e)
    pd.DataFrame(comparison).to_csv(folder/'merged-master-paired-tune-comparison.csv',index=False)
    (folder/'diagnostics.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    print('MERGED MASTER COMPARISON '+json.dumps(dict(emittance=e,results=comparison)),flush=True)


def main():
    OUT.mkdir(parents=True,exist_ok=True);start=time.monotonic()
    state=json.loads((ROOT/'pipeline-state.json').read_text());assert state['production_validation']=='PASS'
    request=json.loads((ROOT/'baseline-request.json').read_text());assert request['binary_sha256']==sha(request['executable'])
    old=json.loads((OLD/'comparison-summary.json').read_text());assert old['status']=='PASS'
    for name,h in old['sources'].items():assert sha(ROOT/'postprocess-helpers'/name)==h,name
    lib=Path(naff.nafflib.__file__).parent.parent
    for name,h in old['dba_library_sha256'].items():assert sha(lib/name)==h,name
    assert metadata.version('nafflib')=='2.1.1'
    report=dict(status='FAIL',analysis_job=os.getenv('SLURM_JOB_ID'),source_head=request['source_head'],source_fingerprint=request['source_fingerprint'],
        new_binary_sha256=request['binary_sha256'],previous_binary_sha256=old['binary_sha256'],previous_summary_sha256=sha(OLD/'comparison-summary.json'),
        method=old['method'],window=old['window'],bare_reference_tunes=Q0.tolist(),comparison=[],diagnostics=[],
        interpretation='Optimized one-GPU build versus original RF and previous merged-master two-GPU production. Physics inputs and full-record NAFF estimator unchanged; hardware/rank differences are labeled, not an isolated same-allocation software speedup.',
        dba_library_sha256=old['dba_library_sha256'],dependencies={n:metadata.version(n)for n in ['numpy','numba','llvmlite','nafflib','pandas','scipy','h5py','matplotlib']},
        analysis_script_sha256=sha(ROOT/'analyze_full_production.py'))
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
    try:
        with ProcessPoolExecutor(max_workers=int(os.getenv('NAFF_WORKERS','6')))as pool:
            naff.POOL=pool;report['sanity']=naff.sanity()
            functions,p0,orbit=reference_functions();assert np.max(abs(np.array(orbit['tunes'])-Q0))<1e-7
            for e in [50,70,90]:
                row,diagnostic=analyze(e,state['production'][str(e)],request,functions,p0,old)
                add_merged_master(e,row,diagnostic)
                report['comparison'].append(row);report['diagnostics'].append(diagnostic)
                (OUT/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
        report['status']='PASS';report['analysis_wall_s']=time.monotonic()-start
    except Exception:
        report['traceback']=traceback.format_exc();(OUT/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');raise
    (OUT/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');pd.DataFrame(report['comparison']).to_csv(OUT/'runtime-and-naff-comparison.csv',index=False)
    lines=['# Optimized full-ten-turn RF benchmark','',report['interpretation'],'',
        '| Emittance | Previous s/turn | New s/turn | Speedup | Previous ΔQx | New ΔQx | Previous ΔQy | New ΔQy |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|']
    for r in report['comparison']:lines.append('| %d | %.3f | %.3f | %.3fx | %.6f | %.6f | %.6f | %.6f |'%(r['emittance'],r['previous_RF_wall_s_per_turn'],r['new_RF_wall_s_per_turn'],r['speedup'],r['previous_RF_delta_Qx'],r['new_RF_delta_Qx'],r['previous_RF_delta_Qy'],r['new_RF_delta_Qy']))
    lines += ['','131072 macroparticles; all available 79–81 spatial records from ten reference turns, no discard/padding; same normalized complex signals, Hann order2, coherence/phase/edge cuts and maximum-depression statistic in |initial s|<0.15 m. Same bare reference tunes used for both builds. Native mainTimer wall maximum includes startup/diagnostics. Paired/common-ID diagnostics and footprint PDFs accompany this table.']
    (OUT/'COMPARISON.md').write_text('\n'.join(lines)+'\n')
    combined=['# Full 10-turn optimized RF comparison','',report['interpretation'],'',
        '| Emittance | Zhou ΔQx | Zhou ΔQy hull (approx.) | Original RF ΔQx | Original RF ΔQy | Previous merged-master ΔQx | Previous merged-master ΔQy | Optimized ΔQx | Optimized ΔQy | Previous merged-master s/turn (2 GPUs) | Optimized s/turn (1 GPU) |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for r in report['comparison']:
        combined.append('| %d | %.6f | %.6f | %.6f | %.6f | %.6f | %.6f | %.6f | %.6f | %.3f | %.3f |'%(r['emittance'],r['paper_delta_Qx'],r['paper_delta_Qy_visible_hull_approx'],r['previous_RF_delta_Qx'],r['previous_RF_delta_Qy'],r['previous_merged_master_delta_Qx'],r['previous_merged_master_delta_Qy'],r['new_RF_delta_Qx'],r['new_RF_delta_Qy'],r['previous_merged_master_wall_s_per_turn'],r['new_RF_wall_s_per_turn']))
    combined+=['','Maximum tune depression is minimum accepted Q minus Q0 in |initial s|<0.15 m; Q0=(3.23315506744,2.81321635039). Same full-record DBA NAFF/Hann order 2 and acceptance cuts. Zhou horizontal PIC values use the reported paper bare Qx=3.233; vertical values are approximate visible-hull estimates using paper Qy=2.813. 131072 macroparticles per case. Runtime includes startup and diagnostics; previous merged-master allocation was two GPUs/ranks and optimized allocation is one.']
    (OUT/'FULL-COMPARISON.md').write_text('\n'.join(combined)+'\n')
    shutil.copyfile(ROOT/'analyze_full_production.py',OUT/'analyze_full_production.py')
    files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
    (OUT/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(OUT))for p in files))
    print('ALL THREE NEW RF NAFF COMPARISONS PASS',flush=True)


if __name__=='__main__':main()
