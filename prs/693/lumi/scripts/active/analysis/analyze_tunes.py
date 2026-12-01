#!/usr/bin/env python3
"""Compare passive KV tune histories with the reported PRAB horizontal core shift."""
from read_timing import read_run_timing
import gc
import json
from pathlib import Path
import re
import sys
import numpy as np
import pandas as pd
from tune_analysis import load_stations,analyze_records,reference_functions


def final_statistics(run):
    text=(run/'benchmark.stat').read_text()
    columns=re.findall(r'&column\s+name=([^,]+),',text)
    rows=[]
    for line in text.splitlines():
        try: values=list(map(float,line.split()))
        except ValueError: continue
        if len(values)==len(columns): rows.append(values)
    frame=pd.DataFrame(rows,columns=columns)
    assert len(frame)>16 and np.isfinite(frame.to_numpy()).all()
    return frame


def analyze_case(root,label,functions,p0,source_labels):
    run=root/'runs'/label
    case=json.loads((run/'case.json').read_text())
    assert (run/'COMPLETED').exists()
    timing=read_run_timing(run)
    log=(run/'run.log').read_text()
    count=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',log)
    assert count and int(count[1])==case['max_steps']
    stats=final_statistics(run)
    # partsOutside is an unimplemented statistic, not a mesh-containment diagnostic.
    raw,station_counts=load_stations(run)
    length=8*(int(round(case['nominal_turns']))-2)
    estimates=analyze_records(raw,functions,p0,length)
    results=pd.DataFrame(estimates)
    results=results.merge(source_labels,on='id',how='left',validate='one_to_one')
    assert results.s_initial_m.notna().all()
    results.to_csv(root/(label+'-tunes.csv'),index=False)
    # Keep a small reproducible trace sample; full crossing records remain in the run folder.
    example_ids=source_labels.sort_values('s_initial_m').iloc[
        np.linspace(0,len(source_labels)-1,32,dtype=int)].id.to_numpy()
    trace=raw[np.isin(raw['id'],example_ids)]
    np.savez_compressed(str(root/(label+'-example-traces.npz')),
                        **{key:trace[key] for key in raw.dtype.names})
    info=dict(case=label,nominal_turns=case['nominal_turns'],integration_steps=case['max_steps'],
              opal_wall_s=timing['main_wall_s'],opal_wall_s_per_turn=timing['wall_s_per_turn'],timing_scope=timing['normalization'],
              input_macroparticles=case['macroparticles'],final_particles=int(stats.numParticles.iloc[-1]),
              particle_loss_fraction=1-float(stats.numParticles.iloc[-1])/case['macroparticles'],
              station_crossings=station_counts,particles_with_records=len(results),
              fit_samples=length,fit_turns=length/8.,discarded_initial_samples=16,
              valid_horizontal=int(results.valid_x.sum()),valid_vertical=int(results.valid_y.sum()),
              final_mean_energy_MeV=float(stats.energy.iloc[-1]),
              final_rms_energy_spread_MeV=float(stats.dE.iloc[-1]),
              mesh_containment='MPI FFT2D5 migration checks actual projected transverse coordinates every solve')
    del raw,estimates,trace
    gc.collect()
    return results,info


def quantile_report(values):
    v=np.asarray(values,dtype=float)
    v=v[np.isfinite(v)]
    if len(v)==0:return {'count':0}
    return dict(count=len(v),minimum=float(v.min()),q01=float(np.quantile(v,.01)),
                q05=float(np.quantile(v,.05)),median=float(np.quantile(v,.5)),
                q95=float(np.quantile(v,.95)),q99=float(np.quantile(v,.99)),maximum=float(v.max()))


def make_plots(root,charged,control,q0,paper):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':11,'axes.linewidth':.8,
                         'savefig.dpi':300,'pdf.fonttype':42,'ps.fonttype':42})
    fig,axes=plt.subplots(1,2,figsize=(11.2,4.5),constrained_layout=True)
    grid=np.linspace(-6,6,49)
    for frame,color,label in ((control,'0.45','Space charge off'),(charged,'#2457a6','OPALX space charge')):
        good=frame[frame.valid_x].copy()
        med=[];low=[];high=[]
        for left,right in zip(grid[:-1],grid[1:]):
            values=good.loc[(good.s_initial_m>=left)&(good.s_initial_m<right),'Qx']
            med.append(values.median());low.append(values.quantile(.05));high.append(values.quantile(.95))
        centres=(grid[:-1]+grid[1:])/2
        axes[0].plot(centres,med,color=color,label=label,lw=1.7)
        axes[0].fill_between(centres,low,high,color=color,alpha=.13,lw=0)
    s=np.linspace(-6,6,501)
    axes[0].plot(s,3.233+(paper['Qx_theory']-3.233)*np.exp(-s*s/(2*1.5**2)),
                 '--',color='#b36b00',lw=1.4,label='Paper theory peak + Gaussian profile')
    axes[0].plot([0],[paper['Qx_PIC']],'o',color='#b22222',ms=6,label='Paper PIC core: {:.4f}'.format(paper['Qx_PIC']))
    axes[0].set(xlabel='Initial longitudinal position $s$ [m]',ylabel='Horizontal tune $Q_x$',
                title='Medians and 5–95% ranges by initial slice')
    axes[0].legend(fontsize=8.5,loc='best',frameon=False)
    good=charged[charged.valid_x&charged.valid_y]
    h=axes[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
    axes[1].axvline(q0[0],color='0.35',ls=':',lw=1)
    axes[1].axhline(q0[1],color='0.35',ls=':',lw=1)
    axes[1].axvline(paper['Qx_PIC'],color='#b22222',ls='--',lw=1,label='Paper horizontal core')
    axes[1].set(xlabel='Horizontal tune $Q_x$',ylabel='Vertical tune $Q_y$',
                title='OPALX KV footprint; dotted lines: bare tunes')
    axes[1].legend(fontsize=8.5,frameon=False,loc='best')
    fig.colorbar(h,ax=axes[1],label='Particles per bin')
    for ax in axes:ax.grid(alpha=.15,lw=.5)
    fig.suptitle('300 MeV KV benchmark: 131,072 macroparticles, 128 cells across the bunch',fontsize=12)
    fig.savefig(str(root/'kv-tune-comparison.png'))
    fig.savefig(str(root/'kv-tune-comparison.pdf'))
    plt.close(fig)


def main(root,labels_path=None):
    functions,p0,orbit=reference_functions()
    q0=orbit['tunes']
    eps=int(round(json.loads((root/'space-charge.json').read_text())['emittance_m_rad']*1e6))
    labels_path=Path(labels_path) if labels_path is not None else Path(__file__).resolve().parent/f'emittance-{eps}-source-labels.npz'
    with np.load(str(labels_path)) as f:
        labels=pd.DataFrame({k:f[k] for k in ('id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps')})
    control,off_info=analyze_case(root,'space-charge-off',functions,p0,labels)
    charged,on_info=analyze_case(root,'space-charge',functions,p0,labels)
    epsilon=json.loads((root/'space-charge.json').read_text())['emittance_m_rad']
    eps=int(round(epsilon*1e6))
    pic,theory={50:(2.7417,2.7631),70:(2.8825,2.8974),90:(2.9694,2.9719)}[eps]
    paper=dict(emittance_pi_mm_mrad=eps,Qx0=3.233,Qz0=2.813,Qx_PIC=pic,
               delta_Qx_PIC=pic-3.233,Qx_theory=theory,delta_Qx_theory=theory-3.233,
               vertical_PIC='No numerical value in paper text')
    core=np.abs(charged.s_initial_m)<.15
    reports={}
    for axis,reference in zip(('x','y'),q0):
        valid=charged['valid_'+axis]
        selected=charged.loc[core&valid]
        assert len(selected)>100,'Insufficient core histories for a tune comparison'
        paired=selected.merge(control.loc[control['valid_'+axis],['id','Q'+axis]],
                              on='id',suffixes=('_sc','_off'))
        reports[axis]=dict(core_candidates=int(core.sum()),core_accepted=len(selected),
                           core_acceptance_fraction=float(len(selected)/max(1,int(core.sum()))),
                           paired_control_accepted=len(paired),core_tunes=quantile_report(selected['Q'+axis]),
                           core_shift_from_bare=quantile_report(selected['Q'+axis]-reference),
                           paired_core_shift=quantile_report(paired['Q'+axis+'_sc']-paired['Q'+axis+'_off']),
                           early_core_tunes=quantile_report(selected['early_Q'+axis]),
                           late_core_tunes=quantile_report(selected['late_Q'+axis]),
                           per_particle_window_drift=quantile_report(selected['late_Q'+axis]-selected['early_Q'+axis]),
                           energy_reference_sensitivity=quantile_report(selected['fixed_Q'+axis]-selected['Q'+axis]))
    core_report=reports['x']['core_tunes']
    rows=[dict(result='Paper PIC core, {} pi mm mrad'.format(eps),Qx=pic,Qx0=3.233,delta_Qx=pic-3.233),
          dict(result='Paper analytical core',Qx=paper['Qx_theory'],Qx0=3.233,delta_Qx=paper['Qx_theory']-3.233)]
    for key in ('q01','q05','median'):
        rows.append(dict(result='OPALX central bunch '+key,Qx=core_report[key],Qx0=q0[0],
                         delta_Qx=core_report[key]-q0[0]))
    pd.DataFrame(rows).to_csv(root/'paper-comparison.csv',index=False)
    summary=dict(bare_tunes=q0,space_charge=on_info,space_charge_off=off_info,core=reports,
                 core_selection='Absolute initial s < 0.15m (0.1 longitudinal sigma); no tune-dependent selection',
                 estimator='Strongest oriented complex frequency; Hann-squared window, continuous peak refinement, phase-winding check; 8 spatial samples/turn; no paper/expected tune window',
                 fit_quality='0<Q<4, at least 2 cycles away from DC/Nyquist, coherence>0.35, abs(FFT-phase winding)<0.05; rejected records retained in CSV',
                 primary_window='Both cases: 8 particle turns after first 2; halves are 4 turns each.',
                 paper=paper,
                 limitations=['Paper production KV input and tune record length unavailable',
                              'Longitudinal self-fields disabled for controlled transverse comparison; paper setting unknown',
                              '763 full-ring cells give 127.9945 cells across 12m; not an adaptive bunch-local mesh',
                              'Transverse physical mesh extent 0.4m; paper extent and exact macroparticle count unspecified',
                              'Initial KV beam uses zero-current optics, not SC matching',
                              'Core quantiles are reported explicitly; the paper does not specify its PIC core extraction statistic',
                              'A single mesh/timestep run does not establish numerical convergence'])
    (root/'comparison-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    make_plots(root,charged,control,q0,paper)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--labels',type=Path,help='Override central emittance-specific source-label file')
    args=parser.parse_args()
    main(args.root.resolve(),args.labels)

