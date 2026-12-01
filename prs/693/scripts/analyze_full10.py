#!/usr/bin/env python3
"""Refit every available station record in completed ten-reference-turn runs."""
import os,json,re,gc,hashlib,shutil,traceback
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-full10-mpl')
import h5py
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
from tune_analysis import load_stations,signals,frequency,reference_functions
from analyze_rf_production import verify_run
from analyze_tunes import final_statistics
from read_timing import read_run_timing
from validate_rf_smokes import digest

B=Path('/flash/project_465002453/2d5-PRAB-PAPER');A=B/'analysis'
O=A/'results/rf-full10-20261128'
Q0=np.array([3.2331550674403444,2.813216350386136])


def fit_all(raw,functions,p0):
    ids,starts,counts=np.unique(raw['id'],return_index=True,return_counts=True)
    same=raw['id'][1:]==raw['id'][:-1]
    consecutive=(raw['station'][1:].astype(int)-raw['station'][:-1].astype(int))%8
    assert not np.any(same&((consecutive!=1)|(np.diff(raw['time'])<=0)))
    assert counts.min()>=79 and counts.max()<=81
    result={'id':ids,'n_crossings':counts}
    for key in ['Qx','Qy','coherence_x','coherence_y','phase_Qx','phase_Qy']:
        result[key]=np.full(len(ids),np.nan)
    for n in np.unique(counts):
        selected=np.flatnonzero(counts==n)
        print('Full-run group N=%s: %s particles'%(n,len(selected)),flush=True)
        for first in range(0,len(selected),512):
            loc=selected[first:first+512]
            block=raw[starts[loc,None]+np.arange(n)]
            x,y=signals(block,functions,p0)
            for axis,signal in [('x',x),('y',y)]:
                q,c,phase=frequency(signal)
                result['Q'+axis][loc]=q;result['coherence_'+axis][loc]=c
                result['phase_Q'+axis][loc]=phase
    for axis in ['x','y']:
        q=result['Q'+axis]
        # Same two-cycle DC/Nyquist separation as the earlier64-sample fit.
        result['valid_'+axis]=(np.isfinite(q)&(q>16./counts)&(q<4-16./counts)&
            (result['coherence_'+axis]>.35)&(abs(q-result['phase_Q'+axis])<.05))
    return pd.DataFrame(result)


def read_case(mode,e,rf_request,old,functions,p0):
    if mode=='rf':
        job=next(j for j in rf_request['production']if j['emittance']==e)
        run,case,labels,stats,physical_time=verify_run(B,rf_request,job)
    else:
        job=next(j for j in old['diagnostics']if j['emittance']==e)
        run=B/('emittance-%s/outputs/prod-%s'%(e,job['job']))
        assert (run/'COMPLETED').exists()
        assert (run/'source-head.txt').read_text().strip()==rf_request['source_head']
        assert (run/'binary.sha256').read_text().split()[0]==rf_request['binary_sha256']
        assert (run/'build-binary.sha256').read_text().split()[0]==rf_request['binary_sha256']
        case=json.loads((run/'case.json').read_text())
        assert case['max_steps']==182825 and case['macroparticles']==131072 and case['dt_s']==2e-11
        assert case.get('relative_energy_spread',0)==0
        labels=pd.read_csv(A/('results/production-f8ac63538915/emittance-%s/space-charge-tunes.csv'%e),
            usecols=['id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps'])
        assert len(labels)==labels.id.nunique()==131072
        stats=final_statistics(run);assert (stats.numParticles==131072).all()
        with h5py.File(str(run/'benchmark.h5'),'r')as f:
            g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
            assert np.array_equal(np.sort(g['id'][:]),np.sort(labels.id))
            for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all()
            physical_time=float(np.ravel(g.attrs['TIME'])[0])
        assert abs(physical_time-case['max_steps']*case['dt_s'])<1.1*case['dt_s']
    folder=O/mode/('emittance-%s'%e);folder.mkdir(parents=True,exist_ok=True)
    raw,counts=load_stations(run)
    fitted=fit_all(raw,functions,p0).merge(labels,on='id',how='left',validate='one_to_one')
    assert len(fitted)==131072 and fitted.s_initial_m.notna().all()
    core=fitted.loc[abs(fitted.s_initial_m)<.15]
    extreme={};winners=[]
    for axis,q0 in zip(['x','y'],Q0):
        good=core.loc[core['valid_'+axis]];assert len(good)>100
        win=good.loc[good['Q'+axis].idxmin()];winners.append(int(win.id))
        extreme[axis]=dict(Q=float(win['Q'+axis]),delta_Q=float(win['Q'+axis]-q0),id=int(win.id),
            coherence=float(win['coherence_'+axis]),phase_Q=float(win['phase_Q'+axis]),
            initial_s_m=float(win.s_initial_m),n_samples=int(win.n_crossings),accepted_core=len(good))
    trace=raw[np.isin(raw['id'],winners)]
    np.savez_compressed(str(folder/'extreme-traces.npz'),**{k:trace[k]for k in trace.dtype.names})
    del raw,trace;gc.collect()
    fitted.to_csv(folder/'particle-tunes.csv.gz',index=False)
    for name in ['timing.dat','case.json','benchmark.in']:shutil.copyfile(str(run/name),str(folder/('native-'+name)))
    timing=read_run_timing(run)
    info=dict(status='PASS',mode=mode,emittance=e,job=str(job['job']),run=str(run),
        physical_time_s=physical_time,minimum_particles=int(stats.numParticles.min()),final_particles=int(stats.numParticles.iloc[-1]),
        station_crossings=counts,record_count_histogram={str(n):int((fitted.n_crossings==n).sum())for n in sorted(fitted.n_crossings.unique())},
        core_candidates=len(core),valid_x=int(fitted.valid_x.sum()),valid_y=int(fitted.valid_y.sum()),
        extremes=extreme,timing=timing)
    (folder/'diagnostics.json').write_text(json.dumps(info,indent=2)+'\n')
    print('FIT COMPLETE '+json.dumps(dict(mode=mode,emittance=e,extremes=extreme)),flush=True)
    return fitted,info


def make_figure(e,rf,off,hulls,paper):
    fig,ax=plt.subplots(1,2,figsize=(11.2,4.5),constrained_layout=True)
    profiles=[]
    for mode,frame,color,style,label in [('rf',rf,'#2457a6','-','OPALX with RF'),('no-rf',off,'#666666','--','OPALX without RF')]:
        rows=[]
        for lo,hi in zip(np.linspace(-6,6,49)[:-1],np.linspace(-6,6,49)[1:]):
            item=dict(mode=mode,s_left_m=lo,s_right_m=hi,s_center_m=(lo+hi)/2)
            for axis in ['x','y']:
                values=frame.loc[(frame.s_initial_m>=lo)&(frame.s_initial_m<hi)&frame['valid_'+axis],'Q'+axis]
                item['Q'+axis+'_min']=values.min();item['accepted_'+axis]=len(values)
            rows.append(item)
        profile=pd.DataFrame(rows);profiles.append(profile)
        ax[0].plot(profile.s_center_m,profile.Qx_min,style,color=color,label=label)
    ax[0].plot([0],[paper],'o',color='#ed8c00',label='Zhou PIC core')
    ax[0].set(xlabel='Initial longitudinal position s [m]',ylabel=r'$Q_x$');ax[0].legend(frameon=False,fontsize=8)
    good=rf.loc[rf.valid_x&rf.valid_y]
    h=ax[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
    goodoff=off.loc[off.valid_x&off.valid_y,['Qx','Qy']].to_numpy()
    polygon=goodoff[ConvexHull(goodoff).vertices];polygon=np.vstack([polygon,polygon[0]])
    ax[1].plot(polygon[:,0],polygon[:,1],color='#666666',lw=1.2,label='No RF: accepted-point hull')
    paperhull=hulls.loc[hulls.emittance==e].sort_values('vertex')[['Qx','Qy']].to_numpy()
    paperhull=np.vstack([paperhull,paperhull[0]])
    ax[1].plot(paperhull[:,0],paperhull[:,1],'--',color='#d0008f',label='Zhou Fig. 6 visible hull (approx.)')
    ax[1].plot(*Q0,'o',mfc='none',mec='blue',mew=1.6,ms=9,label='Bare tune')
    ax[1].set(xlabel=r'$Q_x$',ylabel=r'$Q_y$',title='RF KV footprint and no-RF reference')
    ax[1].legend(frameon=False,fontsize=7.5);fig.colorbar(h,ax=ax[1],label='RF particles per bin')
    fig.suptitle(r'%s $\pi$ mm mrad: all samples from the ten-turn run'%e)
    for ext in ['pdf','png']:fig.savefig(O/('full10-comparison-%s.%s'%(e,ext)))
    plt.close(fig);pd.concat(profiles).to_csv(O/('full10-slices-%s.csv'%e),index=False)


def main():
    O.mkdir(parents=True,exist_ok=True)
    request=json.loads((A/'rf-smoke-request-20261127.json').read_text())
    old=json.loads((A/'results/production-f8ac63538915/comparison-summary.json').read_text())
    previous8=pd.read_csv(A/'results/rf-production-60kv-20261127/paper-and-previous-comparison.csv')
    assert old['binary_sha256']==request['binary_sha256']==digest(request['executable'])
    report=dict(status='FAIL',window='All available ordered records from full10reference-turn run; skip0; N79..81 grouped without padding',
        source_head=request['source_head'],binary_sha256=request['binary_sha256'],bare_tunes=Q0.tolist(),comparison=[],diagnostics=[],
        method='Unchanged signals/frequency/coherence>0.35/abs(FFT-phase)<0.05; same2cycleedgecut16/N<Q<4-16/N; minimum accepted Q in abs(initials)<0.15m',
        sources={name:digest(A/name)for name in ['analyze_full10.py','tune_analysis.py','reference.py','reproduce.py','analyze_rf_production.py','analyze_tunes.py','read_timing.py','validate_rf_smokes.py']})
    try:
        functions,p0,orbit=reference_functions();assert np.max(abs(np.array(orbit['tunes'])-Q0))<1e-7
        hulls=pd.read_csv(A/'data/zhou-fig6-digitized-hulls.csv')
        plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
        for e in [50,70,90]:
            rf,ri=read_case('rf',e,request,old,functions,p0)
            off,oi=read_case('no-rf',e,request,old,functions,p0)
            paired=rf[['id','s_initial_m','source_row']].merge(off[['id','s_initial_m','source_row']],on='id',suffixes=('_rf','_off'),validate='one_to_one')
            assert np.max(abs(paired.s_initial_m_rf-paired.s_initial_m_off))<1e-12
            assert (paired.source_row_rf==paired.source_row_off).all()
            previous=previous8.loc[previous8.emittance_pi_mm_mrad==e].iloc[0]
            row=dict(emittance=e,paper_delta_Qx=float(previous.paper_delta_Qx),
                paper_delta_Qy_visible_hull_approx=float(previous.paper_delta_Qy_visible_hull_approx),
                RF_wall_s_per_turn=ri['timing']['wall_s_per_turn'],noRF_wall_s_per_turn=oi['timing']['wall_s_per_turn'])
            for axis in ['x','y']:
                row['RF_delta_Q'+axis]=ri['extremes'][axis]['delta_Q'];row['noRF_delta_Q'+axis]=oi['extremes'][axis]['delta_Q']
                row['RF_8turn_delta_Q'+axis]=float(previous['delta_Q'+axis+'_maximum_depression'])
                row['noRF_8turn_delta_Q'+axis]=float(previous['previous_delta_Q'+axis])
            make_figure(e,rf,off,hulls,float(previous.paper_Qx))
            report['comparison'].append(row);report['diagnostics'] += [ri,oi]
            (O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
            print('EMITTANCE COMPLETE '+json.dumps(row),flush=True)
        pd.DataFrame(report['comparison']).to_csv(O/'full10-comparison.csv',index=False)
        report['status']='PASS'
    except Exception:
        report['traceback']=traceback.format_exc();(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');raise
    (O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    shutil.copyfile(str(A/'analyze_full10.py'),str(O/'analyze_full10.py'))
    files=sorted(p for p in O.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
    (O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(digest(p),p.relative_to(O))for p in files))
    print('ALL SIX FULL-RUN FITS PASS',flush=True)


if __name__=='__main__':main()
