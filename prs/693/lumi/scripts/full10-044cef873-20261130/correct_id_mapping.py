#!/usr/bin/env python3
"""Attach immutable input-row labels to one-rank fits, then compare physical particles.

Frequency fitting and acceptance decisions are reused bit-for-bit. Native IDs
remain native; reference_id denotes the earlier two-rank ID for the same row.
"""
from pathlib import Path
import os,json,hashlib,shutil,traceback,time
import numpy as np
import pandas as pd
import h5py
import analyze_full_production as prior

R=Path(__file__).resolve().parent
OUT=R/'analysis/results/naff-comparison'
ARCHIVE=R/'analysis/results/attic/naff-comparison-uncorrected-id-map-24155715'
STATE=R/'pipeline-state.json'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def save_state(state):
    tmp=STATE.with_suffix('.tmp');tmp.write_text(json.dumps(state,indent=2)+'\n');tmp.replace(STATE)

def final_state(path):
    with h5py.File(path,'r')as f:
        g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
        order=np.argsort(g['id'][:]);ids=g['id'][:][order]
        assert np.array_equal(ids,np.arange(131072))
        return np.column_stack([g[k][:][order]for k in ['x','y','z','px','py','pz']]),float(np.ravel(g.attrs['TIME'])[0])

def compare_fit(new,old):
    pairs=new.merge(old,on='source_row',suffixes=('_new','_previous'),validate='one_to_one')
    assert len(pairs)==131072
    assert np.array_equal(pairs.reference_id,pairs.id_previous)
    assert np.max(abs(pairs.s_initial_m_new-pairs.s_initial_m_previous))<1e-12
    stats=[]
    for axis in ['x','y']:
        valid='valid_'+axis;q='Q'+axis
        both=pairs[valid+'_new']&pairs[valid+'_previous']
        delta=pairs.loc[both,q+'_new']-pairs.loc[both,q+'_previous']
        core=both&(abs(pairs.s_initial_m_new)<.15)
        stats.append(dict(axis=axis,common_particles=int(both.sum()),common_core=int(core.sum()),
            paired_p95_abs=float(abs(delta).quantile(.95)),paired_max_abs=float(abs(delta).max()),
            gained=int((pairs[valid+'_new']&~pairs[valid+'_previous']).sum()),
            lost=int((~pairs[valid+'_new']&pairs[valid+'_previous']).sum()),
            changed_record_counts=int((pairs.n_crossings_new!=pairs.n_crossings_previous).sum())))
    return pairs,stats

def main():
    start=time.monotonic();state=json.loads(STATE.read_text())
    assert state['production_validation']=='PASS'
    state['status']='CORRECTING_ANALYSIS_ID_MAP';save_state(state)
    old_report=json.loads((ARCHIVE/'comparison-summary.json').read_text());assert old_report['status']=='PASS'
    request=json.loads((R/'baseline-request.json').read_text());assert sha(request['executable'])==request['binary_sha256']
    for name,h in request['inputs'].items():assert sha(R/name)==h,name
    OUT.mkdir(parents=True,exist_ok=True)
    report={k:v for k,v in old_report.items()if k not in ['comparison','diagnostics','analysis_wall_s','analysis_script_sha256']}
    report.update(status='FAIL',analysis_job=os.getenv('SLURM_JOB_ID'),comparison=[],diagnostics=[],
        analysis_script_sha256=sha(__file__),naff_frequencies_recomputed=False,
        id_mapping='One-rank native id equals input source_row. Preserve native id and attach reference_id from the immutable two-rank labels. Pair previous runs by source_row.',
        superseded_analysis=str(ARCHIVE),superseded_analysis_manifest_sha256=sha(ARCHIVE/'SHA256SUMS'))
    original_report=json.loads((R/'reference/previous-rf-naff/comparison-summary.json').read_text())
    merged_report=json.loads((R/'reference/merged-master-naff/comparison-summary.json').read_text())
    hulls=pd.read_csv(R/'reference/zhou-fig6-digitized-hulls.csv')
    prior.plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
    for e in [50,70,90]:
        folder=OUT/('emittance-%s'%e);folder.mkdir(exist_ok=True)
        job=state['production'][str(e)]
        run,case,labels,stats,final_time=prior.verify_run(R,request,dict(emittance=e,job=job))
        timing=prior.read_run_timing(run);assert timing['ranks']==1
        # Labels were prepared for rank-strided IDs in the earlier two-rank run.
        assert np.array_equal(np.sort(labels.source_row),np.arange(131072))
        labels=labels.rename(columns={'id':'reference_id'})
        frequency=pd.read_csv(ARCHIVE/('emittance-%s/particle-tunes.csv.gz'%e))
        label_columns=[c for c in labels if c!='reference_id']
        clean=frequency.drop(columns=label_columns,errors='ignore')
        fitted=clean.merge(labels,left_on='id',right_on='source_row',validate='one_to_one')
        assert len(fitted)==131072 and np.array_equal(fitted.id,fitted.source_row)
        fit_columns=[c for c in clean if c!='id']
        assert fitted.set_index('id')[fit_columns].sort_index().equals(clean.set_index('id')[fit_columns].sort_index()),'frequency/acceptance changed'
        old=pd.read_csv(R/('reference/previous-rf-naff/rf/emittance-%s/particle-tunes.csv.gz'%e))
        merged=pd.read_csv(R/('reference/merged-master-naff/emittance-%s/particle-tunes.csv.gz'%e))
        pairs,comparison=compare_fit(fitted,old);_,merged_comparison=compare_fit(fitted,merged)
        oldrow=next(x for x in original_report['comparison']if x['emittance']==e)
        mergedrow=next(x for x in merged_report['comparison']if x['emittance']==e)
        row=dict(emittance=e,job=job,macroparticles=131072,nominal_turns=timing['nominal_turns'],
            new_gpus=1,previous_merged_master_gpus=2,
            previous_RF_wall_s_per_turn=oldrow['RF_wall_s_per_turn'],new_RF_wall_s_per_turn=timing['wall_s_per_turn'],
            previous_merged_master_job=mergedrow['job'],previous_merged_master_wall_s_per_turn=mergedrow['new_RF_wall_s_per_turn'],
            speedup=oldrow['RF_wall_s_per_turn']/timing['wall_s_per_turn'],
            speedup_vs_merged_master_wall=mergedrow['new_RF_wall_s_per_turn']/timing['wall_s_per_turn'],
            runtime_change_percent=100*(timing['wall_s_per_turn']/oldrow['RF_wall_s_per_turn']-1),
            paper_delta_Qx=oldrow['paper_delta_Qx'],paper_delta_Qy_visible_hull_approx=oldrow['paper_delta_Qy_visible_hull_approx'])
        extrema={};winners=[]
        for axis,q0 in zip(['x','y'],prior.Q0):
            q='Q'+axis;accepted=fitted.loc[(abs(fitted.s_initial_m)<.15)&fitted['valid_'+axis]]
            winner=accepted.loc[accepted[q].idxmin()];winners.append(int(winner.id))
            delta=float(winner[q]-q0)
            row['new_RF_delta_'+q]=delta;row['previous_RF_delta_'+q]=oldrow['RF_delta_'+q]
            row['change_delta_'+q]=delta-oldrow['RF_delta_'+q]
            row['previous_merged_master_delta_'+q]=mergedrow['new_RF_delta_'+q]
            row['change_vs_merged_master_delta_'+q]=delta-mergedrow['new_RF_delta_'+q]
            extrema[axis]=dict(id=int(winner.id),reference_id=int(winner.reference_id),source_row=int(winner.source_row),
                Q=float(winner[q]),delta_Q=delta,coherence=float(winner['coherence_'+axis]),
                phase_Q=float(winner['phase_'+q]),accepted_core=len(accepted),n_samples=int(winner.n_crossings))
        # Independent physical-state check of the analytic rank/source-row map.
        baseline_run=Path(request['reference_full_production_root'])/('emittance-%s/outputs/prod-%s'%(e,mergedrow['job']))
        new_state,t=final_state(run/'benchmark.h5');baseline_state,old_time=final_state(baseline_run/'benchmark.h5');assert t==old_time
        byrow=labels.sort_values('source_row');assert np.array_equal(byrow.source_row,np.arange(131072))
        mapped=baseline_state[byrow.reference_id.to_numpy(dtype=int)]
        final_rows=[]
        for i,name in enumerate(['x','y','z','px','py','pz']):
            delta=new_state[:,i]-mapped[:,i];scale=float(np.std(mapped[:,i]))
            final_rows.append(dict(coordinate=name,paired_by='source_row',baseline_std=scale,
                new_std=float(np.std(new_state[:,i])),std_relative_change=float(np.std(new_state[:,i])/scale-1),
                rms_delta=float(np.sqrt(np.mean(delta*delta))),rms_delta_over_std=float(np.sqrt(np.mean(delta*delta))/scale),
                max_abs_delta=float(abs(delta).max())))
        pd.DataFrame(final_rows).to_csv(folder/'final-particle-comparison.csv',index=False)
        # Saved NPZ came from a FINAL snapshot. It is only an independent map cross-check.
        audit=R/('analysis/final-state-id-map-%s.npz'%e)
        with np.load(audit)as check:
            assert np.array_equal(check['new_id'],np.arange(131072))
            assert np.array_equal(check['old_id'],byrow.reference_id.to_numpy())
        raw,station_counts=prior.load_stations(run);trace=raw[np.isin(raw['id'],winners)]
        np.savez_compressed(folder/'extreme-traces.npz',**{k:trace[k]for k in trace.dtype.names});del raw,trace
        longitudinal=prior.longitudinal_checks(run,case,labels.rename(columns={'reference_id':'id'}),folder,e)
        fitted.to_csv(folder/'particle-tunes.csv.gz',index=False);pairs.to_csv(folder/'paired-particle-tunes.csv.gz',index=False)
        for name in ['timing.dat','case.json','benchmark.in']:shutil.copyfile(run/name,folder/('native-'+name))
        diagnostic=dict(status='PASS',emittance=e,job=job,run=str(run),minimum_particles=int(stats.numParticles.min()),final_particles=131072,
            final_time_s=final_time,station_crossings=station_counts,record_count_histogram={str(n):int((fitted.n_crossings==n).sum())for n in sorted(fitted.n_crossings.unique())},
            extremes=extrema,paired_comparison=comparison,merged_master_comparison=merged_comparison,
            final_particle_comparison=final_rows,timing=timing,longitudinal=longitudinal,
            fits_reused_sha256=sha(ARCHIVE/('emittance-%s/particle-tunes.csv.gz'%e)),
            mapping_audit_sha256=sha(audit),naff_fit_columns_unchanged=True)
        (folder/'diagnostics.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
        pd.DataFrame(merged_comparison).to_csv(folder/'merged-master-paired-tune-comparison.csv',index=False)
        prior.figure(e,fitted,old,oldrow['paper_delta_Qx']+3.233,hulls)
        report['comparison'].append(row);report['diagnostics'].append(diagnostic)
        print('CORRECTED CASE PASS '+json.dumps(row),flush=True)
    report.update(status='PASS',analysis_wall_s=time.monotonic()-start)
    (OUT/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    pd.DataFrame(report['comparison']).to_csv(OUT/'runtime-and-naff-comparison.csv',index=False)
    lines=['# Full 10-turn RF benchmark: input-row-corrected comparison','',report['interpretation'],'',report['id_mapping'],'',
        '| Emittance | Zhou ΔQx | Zhou ΔQy hull (approx.) | Previous merged-master ΔQx | Previous merged-master ΔQy | Optimized ΔQx | Optimized ΔQy | Previous s/turn (2 GPUs) | Optimized s/turn (1 GPU) |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for x in report['comparison']:
        lines.append('| %d | %.6f | %.6f | %.6f | %.6f | %.6f | %.6f | %.3f | %.3f |'%(x['emittance'],x['paper_delta_Qx'],x['paper_delta_Qy_visible_hull_approx'],x['previous_merged_master_delta_Qx'],x['previous_merged_master_delta_Qy'],x['new_RF_delta_Qx'],x['new_RF_delta_Qy'],x['previous_merged_master_wall_s_per_turn'],x['new_RF_wall_s_per_turn']))
    lines+=['','131072 particles per case. Full 79–81 spatial records, same DBA NAFF 2.1.1/Hann order 2, acceptance cuts and maximum core depression in |initial s|<0.15 m. No frequency refitting or tolerance changes in the ID-map correction. Q0=(3.23315506744,2.81321635039); paper Qx=3.233, Qy=2.813. The paper vertical boundary is a digitized approximate hull. Runtime includes startup and diagnostics; hardware differs as labeled. The superseded ID-mismatched comparison is archived and must not be used.']
    (OUT/'FULL-COMPARISON.md').write_text('\n'.join(lines)+'\n')
    shutil.copyfile(__file__,OUT/'correct_id_mapping.py')
    files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
    (OUT/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(OUT))for p in files))
    state.update(status='COMPLETE',analysis_id_mapping='CORRECTED',comparison=report['comparison'],corrected_analysis_job=os.getenv('SLURM_JOB_ID'))
    state['gates']['analysis_original']=state['gates']['analysis'];state['gates']['analysis']=os.getenv('SLURM_JOB_ID');save_state(state)
    print('ALL THREE SOURCE-ROW-CORRECTED COMPARISONS PASS',flush=True)

if __name__=='__main__':
    try:main()
    except Exception:
        s=json.loads(STATE.read_text());s.update(status='FAILED',failed_phase='correct_id_mapping',traceback=traceback.format_exc());save_state(s);raise
