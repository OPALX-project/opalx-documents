#!/usr/bin/env python3
"""Validate completed RF production and compare the unchanged maximum estimator."""
import argparse, datetime, gc, hashlib, json, os, re, subprocess, traceback
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-rf-production-mpl')
import h5py
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import linregress
from analyze_tunes import final_statistics
from tune_analysis import load_stations, analyze_records, reference_functions
from read_timing import read_run_timing
from validate_rf_smokes import digest, probes, bracket, moments, BETA, C, TOLERANCES, check_range


def verify_run(base, request, job):
    e=job['emittance'];run=base/('emittance-%s/outputs/prod-%s'%(e,job['job']))
    assert (run/'COMPLETED').exists(), 'production incomplete'
    assert (run/'binary.sha256').read_text().split()[0]==request['binary_sha256']
    assert Path((run/'executable-path.txt').read_text().strip()).resolve()==Path(request['executable']).resolve()
    snap=run/'input-snapshot'
    subprocess.run(['sha256sum','--check','SHA256SUMS'],cwd=str(snap),check=True,stdout=subprocess.DEVNULL)
    mapping={'lattice.in':'lattice.in','emittance-%s-particles.dat'%e:'emittance-%s-particles.dat'%e,
      'emittance-%s/reference-path.dat'%e:'reference-path.dat',
      'analysis/emittance-%s-source-labels.npz'%e:'emittance-%s-source-labels.npz'%e,
      'emittance-%s/emittance-%s-prod.in'%(e,e):'benchmark.in',
      'emittance-%s/emittance-%s-prod.json'%(e,e):'case.json'}
    for source,name in mapping.items():
        assert digest(snap/name)==request['inputs'][source], source
    assert digest(run/'benchmark.in')==request['inputs']['emittance-%s/emittance-%s-prod.in'%(e,e)]
    assert digest(run/'case.json')==request['inputs']['emittance-%s/emittance-%s-prod.json'%(e,e)]
    case=json.loads((snap/'case.json').read_text())
    assert case['macroparticles']==131072 and case['max_steps']==182825 and case['dt_s']==2e-11
    assert case['rf']['gap_count']==2 and case['rf']['voltage_per_gap_V']==60000
    assert case['rms_kinetic_energy_spread_MeV']==.6
    with np.load(str(snap/('emittance-%s-source-labels.npz'%e))) as z:
        labels=pd.DataFrame({k:z[k] for k in ['id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps','delta_E_initial_MeV']})
    with h5py.File(str(run/'benchmark.h5'),'r') as f:
        g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
        assert np.array_equal(np.sort(g['id'][:]),np.sort(labels.id))
        for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all(),key
        final_time=float(np.ravel(g.attrs['TIME'])[0])
        assert abs(final_time-case['max_steps']*case['dt_s'])<1.1*case['dt_s'], final_time
    log=(run/'run.log').read_text()
    count=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',log)
    assert count and int(count[1])==case['max_steps'], 'integration step count'
    stats=final_statistics(run)
    assert (stats.numParticles==case['macroparticles']).all(), 'particle loss'
    return run,case,labels,stats,final_time


def longitudinal_checks(run,case,labels,out,e):
    T=1./case['rf']['frequency_Hz'];s0=probes(run/'station-0.h5')
    s0['reference_turn']=np.rint(s0.time/T).astype(int)
    common=s0.loc[s0.reference_turn==9].copy()
    assert len(common)==len(labels) and np.array_equal(np.sort(common.id),np.sort(labels.id))
    common['s_m']=-BETA*C*(common.time-9*T);common['dE_MeV']=common.E_MeV-300.
    m=moments(common.s_m,common.dE_MeV)
    check_range(m['sigma_s_m'],TOLERANCES['sigma_s_m'],'turn9 sigma_s')
    check_range(m['sigma_E_MeV'],TOLERANCES['sigma_E_MeV'],'turn9 sigma_E')
    assert abs(m['mean_s_m'])<TOLERANCES['centroid_s_abs_m']
    assert abs(m['mean_dE_MeV'])<TOLERANCES['centroid_E_abs_MeV']
    fig,ax=plt.subplots(1,2,figsize=(9.6,3.8),constrained_layout=True)
    for axis,s,de,title in [(ax[0],labels.s_initial_m,labels.delta_E_initial_MeV,'Initial'),
                            (ax[1],common.s_m,common.dE_MeV,'Common station, turn 9')]:
        h=axis.hexbin(s,de,gridsize=90,mincnt=1,bins='log',cmap='viridis',rasterized=True)
        axis.set(xlim=(-6.2,6.2),ylim=(-2.5,2.5),xlabel='s [m]',ylabel=r'$\Delta E$ [MeV]',title=title)
    fig.colorbar(h,ax=ax[1],label='Particles per bin');fig.suptitle(r'%s $\pi$ mm mrad, RF production'%e)
    for ext in ['png','pdf']:fig.savefig(out/('longitudinal.'+ext))
    plt.close(fig)
    gaps=[]
    for j,before_idx in enumerate([0,4]):
        center=probes(run/('rf-gap-%s.h5'%j))
        assert np.array_equal(np.sort(center.id.unique()),np.sort(labels.id))
        before=s0 if j==0 else probes(run/'station-4.h5')
        # Complete same physical revolution for both gaps; no leading/trailing pass mixing.
        cycle=np.rint(before.time/T-(.5 if j else 0)).astype(int)
        before=before.loc[cycle==8]
        after=probes(run/('station-%s.h5'%(before_idx+1)))
        block=bracket(before,center,after)
        assert len(block)==len(labels)
        phi=np.angle(np.exp(1j*(2*np.pi*case['rf']['frequency_Hz']*block.time_center+case['rf']['phase_offsets_rad'][j])))
        fit=linregress(np.sin(phi),block.E_after-block.E_MeV)
        mean=float(np.angle(np.mean(np.exp(1j*phi))));sigma=float(np.std(np.angle(np.exp(1j*(phi-mean)))))
        voltage=float(1000*fit.slope)
        check_range(voltage,TOLERANCES['fitted_voltage_kV'],'RF voltage')
        check_range(sigma,TOLERANCES['phase_sigma_rad'],'RF phase sigma')
        assert abs(mean)<TOLERANCES['phase_mean_abs_rad'] and 1000*fit.stderr<TOLERANCES['voltage_standard_error_max_kV']
        gaps.append(dict(gap=j,particles=len(block),total_crossings=len(center),reference_cycle=8,
            voltage_kV=voltage,standard_error_kV=float(1000*fit.stderr),phase_mean_rad=mean,
            phase_sigma_rad=sigma,fit_R_squared=float(fit.rvalue**2)))
    common[['id','s_m','dE_MeV']].to_csv(out/'longitudinal-turn9.csv.gz',index=False)
    return dict(common_reference_turn=9,moments=m,rf_gaps=gaps)


def analyze_one(base,request,job,functions,p0,q0,old,hulls,out):
    e=job['emittance'];folder=out/('emittance-%s'%e);folder.mkdir(exist_ok=True)
    run,case,labels,stats,final_time=verify_run(base,request,job)
    timing=read_run_timing(run)
    raw,counts=load_stations(run)
    estimates=pd.DataFrame(analyze_records(raw,functions,p0,64,skip=16))
    estimates=estimates.merge(labels,on='id',how='left',validate='one_to_one')
    assert len(estimates)==131072 and estimates.s_initial_m.notna().all()
    assert estimates.complete_station_sequence.all(), 'nonconsecutive probe histories'
    assert estimates.n_crossings.min()>=79 and estimates.n_crossings.max()<=81, 'unexpected record duration'
    # A fixed ten-reference-turn stop permits 79--81 spatial records with finite
    # energy spread. Preserve the original requirement of 80 complete records.
    assert min(counts)>=9*131072 and max(counts)<=11*131072
    example_ids=labels.sort_values('s_initial_m').iloc[np.linspace(0,len(labels)-1,32,dtype=int)].id.to_numpy()
    trace=raw[np.isin(raw['id'],example_ids)]
    np.savez_compressed(str(folder/'example-traces.npz'),**{k:trace[k] for k in trace.dtype.names})
    del raw,trace;gc.collect()
    core=estimates.loc[abs(estimates.s_initial_m)<.15]
    prior=old.loc[old.emittance_pi_mm_mrad==e].iloc[0]
    paper_pic={50:2.7417,70:2.8825,90:2.9694}[e]
    row=dict(emittance_pi_mm_mrad=e,job=job['job'],core_candidates=len(core),
        core_enough_samples=int(core.enough_samples.sum()),paper_Qx=paper_pic,
        paper_delta_Qx=paper_pic-3.233,paper_Qy_visible_hull_min=float(hulls.loc[hulls.emittance==e,'Qy'].min()),
        wall_s=timing['main_wall_s'],wall_s_per_turn=timing['wall_s_per_turn'],
        previous_wall_s_per_turn=float(prior.wall_s_per_turn))
    row['paper_delta_Qy_visible_hull_approx']=row['paper_Qy_visible_hull_min']-2.813
    extrema={}
    for axis,reference in zip(['x','y'],q0):
        accepted=core.loc[core['valid_'+axis]]
        assert len(accepted)>100, 'insufficient accepted core fits'
        winner=accepted.loc[accepted['Q'+axis].idxmin()]
        row['accepted_core_'+axis]=len(accepted);row['Q'+axis+'_core_min']=float(winner['Q'+axis])
        row['delta_Q'+axis+'_maximum_depression']=float(winner['Q'+axis]-reference)
        row['previous_delta_Q'+axis]=float(prior['delta_Q'+axis+'_maximum_depression'])
        row['RF_minus_previous_delta_Q'+axis]=row['delta_Q'+axis+'_maximum_depression']-row['previous_delta_Q'+axis]
        extrema[axis]={k:(bool(winner[k]) if isinstance(winner[k],(bool,np.bool_)) else float(winner[k]))
            for k in ['id','Q'+axis,'coherence_'+axis,'phase_Q'+axis,'fixed_Q'+axis,
                      's_initial_m','delta_E_initial_MeV','n_crossings']}
    row['delta_Qx_minus_paper']=row['delta_Qx_maximum_depression']-row['paper_delta_Qx']
    row['runtime_change_percent']=100*(row['wall_s_per_turn']/row['previous_wall_s_per_turn']-1)
    estimates.to_csv(folder/'particle-tunes.csv.gz',index=False)
    slices=[]
    for lo,hi in zip(np.linspace(-6,6,49)[:-1],np.linspace(-6,6,49)[1:]):
        item=dict(s_left_m=lo,s_right_m=hi,s_center_m=(lo+hi)/2)
        for axis in ['x','y']:
            values=estimates.loc[(estimates.s_initial_m>=lo)&(estimates.s_initial_m<hi)&estimates['valid_'+axis],'Q'+axis]
            item['Q'+axis+'_min']=values.min();item['accepted_'+axis]=len(values)
        slices.append(item)
    slices=pd.DataFrame(slices);slices.to_csv(folder/'max-depression-slices.csv',index=False)
    fig,ax=plt.subplots(1,2,figsize=(11.2,4.5),constrained_layout=True)
    ax[0].plot(slices.s_center_m,slices.Qx_min,label='OPALX RF: minimum accepted tune')
    ax[0].plot([0],[paper_pic],'o',label='Zhou PIC core')
    ax[0].set(xlabel='Initial longitudinal position s [m]',ylabel=r'$Q_x$');ax[0].legend(frameon=False,fontsize=8)
    good=estimates.loc[estimates.valid_x&estimates.valid_y]
    h=ax[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
    hull=hulls.loc[hulls.emittance==e].sort_values('vertex')[['Qx','Qy']].to_numpy();hull=np.vstack([hull,hull[0]])
    ax[1].plot(hull[:,0],hull[:,1],'--',color='#d0008f',label='Zhou Fig. 6 visible hull (approx.)')
    ax[1].plot(*q0,'o',mfc='none',mec='blue',mew=1.6,ms=9,label='Bare tune')
    ax[1].set(xlabel=r'$Q_x$',ylabel=r'$Q_y$',title='RF production KV footprint');ax[1].legend(frameon=False,fontsize=8)
    fig.colorbar(h,ax=ax[1],label='Particles per bin');fig.suptitle(r'%s $\pi$ mm mrad; 10 tracked turns, 8-turn fit'%e)
    for ext in ['png','pdf']:fig.savefig(folder/('paper-comparison.'+ext))
    plt.close(fig)
    longitudinal=longitudinal_checks(run,case,labels,folder,e)
    info=dict(emittance=e,job=job['job'],status='PASS',final_particles=int(stats.numParticles.iloc[-1]),
        minimum_particles=int(stats.numParticles.min()),lost_particles=0,physical_time_s=final_time,
        integration_steps=182825,station_crossings=counts,minimum_records=int(estimates.n_crossings.min()),
        maximum_records=int(estimates.n_crossings.max()),enough_samples=int(estimates.enough_samples.sum()),
        valid_x=int(estimates.valid_x.sum()),valid_y=int(estimates.valid_y.sum()),
        final_mean_energy_MeV=float(stats.energy.iloc[-1]),final_rms_energy_spread_MeV=float(stats.dE.iloc[-1]),
        extreme_particles=extrema,longitudinal=longitudinal,timing=timing)
    (folder/'diagnostics.json').write_text(json.dumps(info,indent=2)+'\n')
    (folder/'comparison.json').write_text(json.dumps(row,indent=2)+'\n')
    print('CASE COMPLETE '+json.dumps(row),flush=True)
    return row,info


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,default=Path('/flash/project_465002453/2d5-PRAB-PAPER'))
    args=parser.parse_args();base=args.base;a=base/'analysis'
    request=json.loads((a/'rf-smoke-request-20261127.json').read_text())
    assert request['smoke_gate_status']=='PASS' and len(request['production'])==3
    assert digest(request['executable'])==request['binary_sha256']
    out=a/'results/rf-production-60kv-20261127';out.mkdir(exist_ok=True)
    report=dict(status='FAIL',source_head=request['source_head'],binary_sha256=request['binary_sha256'],
        analysis='Same original estimator: minimum accepted Q in abs(initial s)<0.15m minus bare tune; maximum depression, no median',
        fit='64 spatial samples after16; identical energy-dependent optics, frequency/phase and quality filters to no-RF analysis',
        comparison=[],diagnostics=[],limitations=[
          'RF cases also introduce0.6MeV rms energy spread; difference from no-RF includes both changes and two extra RF probe outputs',
          'Zhou vertical estimates are approximate visible Figure6 hull minima, not numerical PIC core values',
          'Maximum is sample-size/fit-quality sensitive; finite energy spread can leave79records at fixed10-reference-turn stop; unchanged fit requires80',
          'Longitudinal self-fields disabled; full-ring128x128x763 gives approximately128cells across nominal12m bunch',
          'Ten turns and one grid/time step do not establish long-term matching or numerical convergence'])
    try:
        functions,p0,orbit=reference_functions();q0=np.array([3.2331550674403444,2.813216350386136])
        assert np.max(abs(np.array(orbit['tunes'])-q0))<1e-7
        report['bare_tunes']=q0.tolist()
        old=pd.read_csv(a/'results/production-f8ac63538915/paper-comparison.csv')
        hulls=pd.read_csv(a/'data/zhou-fig6-digitized-hulls.csv')
        report['analysis_source_sha256']={name:digest(a/name) for name in
            ['analyze_rf_production.py','analyze_tunes.py','tune_analysis.py','reference.py','reproduce.py','read_timing.py','validate_rf_smokes.py']}
        report['comparison_source_sha256']={'previous_no_RF':digest(a/'results/production-f8ac63538915/paper-comparison.csv'),
                                         'zhou_hull':digest(a/'data/zhou-fig6-digitized-hulls.csv')}
        plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
        for job in request['production']:
            row,info=analyze_one(base,request,job,functions,p0,q0,old,hulls,out)
            report['comparison'].append(row);report['diagnostics'].append(info)
            (out/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
        frame=pd.DataFrame(report['comparison']);frame.to_csv(out/'paper-and-previous-comparison.csv',index=False)
        report['status']='PASS';report['completed_UTC']=datetime.datetime.utcnow().isoformat()+'Z'
    except Exception:
        report['traceback']=traceback.format_exc()
        (out/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
        raise
    (out/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    text='# RF production: Zhou and previous no-RF comparison\n\nAll three completed production diagnostics passed. '
    text+='131072 particles per case,10 nominalturns,2MPI/2GPU. Two60kVgaps and0.6MeV rms initial spread;20psstep.\n\n'
    text+='Signed shift=Q-Q0. Maximum depression=min accepted core tune minus bare tune. Core |initials|<0.15m;64samplesafter16. '
    text+='Numerical frequency extraction and quality filters are unchanged from the no-RF result.\n\n```csv\n'
    text+=frame.to_csv(index=False)+'```\n\n'
    text+='Zhou horizontal PIC values are reported numerical core tunes; vertical values are APPROXIMATE visible Figure6 hull minima. '
    text+='The paper does not tabulate vertical PIC core values. See stored hull provenance for image-resolution/threshold limits.\n\n'
    text+='Native timing.dat mainTimer wall maximum divided by nominal trackedturns; startup/diagnosticsincluded. '
    text+='Both RF and0.6MeV energyspread were added together; runtime also includes two extra RF probes. '
    text+='Longitudinalself-fieldsremainoff.\n\n'
    text+='Per-particle estimates, extraction trace samples, footprints, slice maxima, turn9 longitudinal phase space, '
    text+='RF operation checks and detailed diagnostics are under emittance-50/70/90. Full native trajectories remain in production output folders.\n'
    (out/'README.md').write_text(text)
    print('ALL CASES PASS',flush=True)


if __name__=='__main__':main()
