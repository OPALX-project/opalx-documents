#!/usr/bin/env python3
"""Full-record exact NAFF and physical validation; match by source row."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from pathlib import Path
import hashlib,json,re,time
from concurrent.futures import ProcessPoolExecutor
import importlib.metadata as metadata
import numpy as np
import pandas as pd
import h5py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import analyze_naff_full10 as naff
from tune_analysis import reference_functions,load_stations
from analyze_tunes import final_statistics
from read_timing import read_run_timing

R=Path(__file__).resolve().parent
A=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis')
OLD=A/'results/naff-full10-20261128'
PREVIOUS=A/'benchmarks/full10-044cef873-20261130/analysis/results/naff-comparison'
OUT=R/'results'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    start=time.monotonic()
    run=R/'run'
    assert (run/'COMPLETED').exists()
    assert (R/'BUILD_AND_SMOKE_PASS').exists()
    assert json.loads((R/'startup-validation.json').read_text())['status']=='PASS'
    binary_hash=(R/'binary.sha256').read_text().split()[0]
    assert sha(R/'bin/opalx')==binary_hash
    case=json.loads((run/'case.json').read_text())
    assert case['macroparticles']==131072 and case['max_steps']==182825 and case['dt_s']==2e-11
    for name in ['benchmark.in','case.json','reference-path.dat']:
        assert sha(run/name)==sha(R/'input-snapshot'/name),name
    with h5py.File(run/'benchmark.h5','r') as f:
        version=f.attrs['OPAL_version']
        if isinstance(version,bytes):version=version.decode()
        assert '10a229c3ddd417f3ca915b74e1ff154848567a8d' in str(version)
        g=f[max(f,key=lambda n:int(n.split('#')[-1]))]
        ids=g['id'][:].astype(int)
        assert np.array_equal(np.sort(ids),np.arange(131072))
        for name in ['x','y','z','px','py','pz']:assert np.isfinite(g[name][:]).all()
        steps=int(np.ravel(g.attrs['GlobalTrackStep'])[0])
        clock=float(np.ravel(g.attrs['TIME'])[0])
        assert steps==182825 and abs(clock-182825*2e-11)<2e-16
        final_rms_x=np.ravel(g.attrs['RMSX']).tolist()
        final_energy=float(np.ravel(g.attrs['ENERGY'])[0])
        final_spread=float(np.ravel(g.attrs['dE'])[0])
    stats=final_statistics(run)
    assert (stats.numParticles==131072).all()
    stats.to_csv(OUT/'tracking-statistics.csv',index=False)
    timing=read_run_timing(run)
    with np.load(R/'input-snapshot/emittance-90-source-labels.npz') as z:
        labels=pd.DataFrame({k:z[k] for k in ['id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps','delta_E_initial_MeV']})
    labels['historical_two_rank_id']=labels.id
    labels['id']=labels.source_row
    assert np.array_equal(np.sort(labels.id),np.arange(131072))
    previous_summary=json.loads((OLD/'comparison-summary.json').read_text())
    helpers=['analyze_naff_full10.py','tune_analysis.py','reference.py','reproduce.py']
    for name in helpers:assert sha(A/name)==previous_summary['sources'][name],name
    library=Path(naff.nafflib.__file__).parent.parent
    assert metadata.version('nafflib')=='2.1.1'
    for name,digest in previous_summary['dba_library_sha256'].items():assert sha(library/name)==digest,name
    functions,p0,orbit=reference_functions()
    q0=np.array(previous_summary['bare_tunes'])
    assert np.max(abs(np.array(orbit['tunes'])-q0))<1e-7
    raw,station_counts=load_stations(run)
    with ProcessPoolExecutor(max_workers=6) as pool:
        naff.POOL=pool
        sanity=naff.sanity()
        fitted=naff.fit_all_naff(raw,functions,p0).merge(labels,on='id',how='left',validate='one_to_one')
    assert len(fitted)==131072 and fitted.source_row.notna().all()
    assert not any(event['type']=='exception' for event in naff.CURRENT['events'])
    fitted.to_csv(OUT/'particle-tunes.csv.gz',index=False)
    extrema={}
    core=abs(fitted.s_initial_m)<.15
    winners=[]
    for axis,bare in zip(['x','y'],q0):
        good=fitted.loc[core&fitted['valid_'+axis]]
        winner=good.loc[good['Q'+axis].idxmin()]
        winners.append(int(winner.id))
        extrema[axis]=dict(Q=float(winner['Q'+axis]),delta_Q=float(winner['Q'+axis]-bare),
            id=int(winner.id),source_row=int(winner.source_row),coherence=float(winner['coherence_'+axis]),
            phase_Q=float(winner['phase_Q'+axis]),n_samples=int(winner.n_crossings),accepted_core=len(good))
    trace=raw[np.isin(raw['id'],winners)]
    np.savez_compressed(OUT/'extreme-traces.npz',**{k:trace[k] for k in trace.dtype.names})
    del raw,trace
    comparisons={}
    for label,path,summaryfile in [
        ('original_two_gpu',OLD/'rf/emittance-90/particle-tunes.csv.gz',OLD/'comparison-summary.json'),
        ('optimized_one_gpu',PREVIOUS/'emittance-90/particle-tunes.csv.gz',PREVIOUS/'comparison-summary.json')]:
        old=pd.read_csv(path)
        pair=fitted.merge(old,on='source_row',suffixes=('_new','_old'),validate='one_to_one')
        assert len(pair)==131072 and np.max(abs(pair.s_initial_m_new-pair.s_initial_m_old))<1e-12
        summary=json.loads(summaryfile.read_text())
        if label=='original_two_gpu':
            wall=next(row['RF_wall_s_per_turn'] for row in summary['comparison'] if row['emittance']==90)
        else:wall=next(row['new_RF_wall_s_per_turn'] for row in summary['comparison'] if row['emittance']==90)
        item=dict(source=str(path),source_sha256=sha(path),reference_wall_s_per_turn=wall,
                  runtime_ratio=timing['wall_s_per_turn']/wall,planes={})
        for axis,bare in zip(['x','y'],q0):
            common=pair['valid_'+axis+'_new']&pair['valid_'+axis+'_old']
            delta=pair.loc[common,'Q'+axis+'_new']-pair.loc[common,'Q'+axis+'_old']
            oldcore=old.loc[(abs(old.s_initial_m)<.15)&old['valid_'+axis]]
            item['planes'][axis]=dict(old_core_Q=float(oldcore['Q'+axis].min()),new_core_Q=extrema[axis]['Q'],
                difference_core_Q=extrema[axis]['Q']-float(oldcore['Q'+axis].min()),
                paired_common=int(common.sum()),paired_median_abs=float(np.median(abs(delta))),
                paired_p95_abs=float(np.quantile(abs(delta),.95)),paired_max_abs=float(abs(delta).max()),
                new_accepted=int(fitted['valid_'+axis].sum()),old_accepted=int(old['valid_'+axis].sum()))
        comparisons[label]=item
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
    fig,ax=plt.subplots(figsize=(5.5,5),layout='constrained')
    good=fitted.loc[fitted.valid_x&fitted.valid_y]
    h=ax.hist2d(good.Qx,good.Qy,bins=[np.arange(2.86,3.291,.002),np.arange(2.43,2.891,.002)],
                 norm=LogNorm(),cmin=1,cmap='viridis')
    assert int(np.nansum(h[0]))==len(good), 'Accepted tune points outside plotted bounds'
    h[3].set_rasterized(True)
    hull=pd.read_csv(A/'data/zhou-fig6-digitized-hulls.csv')
    polygon=hull.loc[hull.emittance==90].sort_values('vertex')[['Qx','Qy']].to_numpy()
    polygon=np.vstack([polygon,polygon[0]])
    ax.plot(polygon[:,0],polygon[:,1],'--',color='#c60088',lw=1.3,label='Zhou et al. (approx. hull)')
    ax.plot(*q0,'o',mfc='none',mec='#0056a6',ms=7,label='Zero-current tune')
    ax.set(xlabel=r'$Q_x$',ylabel=r'$Q_y$',aspect='equal')
    ax.legend(frameon=False,fontsize=8,loc='upper left')
    fig.colorbar(h[3],ax=ax,label='Accepted particles per bin')
    for ext in ['png','pdf']:fig.savefig(OUT/('naff-footprint-90-rf.'+ext))
    plt.close(fig)
    result=dict(status='PASS',scope='PR705 90pi RF/NONE ten-turn physical tracking and exact full-record NAFF validation; numerical changes quantified without changing acceptance thresholds.',
        production_job=(run/'slurm-job.txt').read_text().split('JobId=')[1].split()[0],analysis_job=os.environ.get('SLURM_JOB_ID'),
        source_head='10a229c3ddd417f3ca915b74e1ff154848567a8d',binary_sha256=binary_hash,
        mpi_ranks=1,gpu='one MI250 GCD (HIP gfx90a)',pipe_mode='NONE',RF='two60kV gaps;0.6MeV rms initial spread',
        particles=131072,minimum_particles=int(stats.numParticles.min()),steps=steps,physical_time_s=clock,
        final_energy_MeV=final_energy,final_rms_energy_spread_MeV=final_spread,final_rms_xyz_m=final_rms_x,
        station_crossings=station_counts,record_histogram={str(n):int((fitted.n_crossings==n).sum()) for n in sorted(fitted.n_crossings.unique())},
        bare_tunes=q0.tolist(),extrema=extrema,comparisons=comparisons,timing=timing,sanity=sanity,
        naff_events=naff.CURRENT['events'],serial_worker_checks=naff.CURRENT['serial_checks'],
        method=previous_summary['method'],window=previous_summary['window'],analysis_wall_s=time.monotonic()-start)
    result['postprocess_sha256']={name:sha(A/name) for name in helpers}
    result['analysis_script_sha256']=sha(R/'analyze_run.py')
    result['known_unit_test_failure']=json.loads((R/'known-unit-test-failure.json').read_text())
    result['status']='RUN_VALIDATED_WITH_UNIT_TEST_WARNING'
    (OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print('RUN_AND_NAFF_PASS '+json.dumps(result),flush=True)


if __name__=='__main__':main()
