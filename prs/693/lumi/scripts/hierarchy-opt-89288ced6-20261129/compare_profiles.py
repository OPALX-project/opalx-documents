#!/usr/bin/env python3
"""Compare identical short inputs with the frozen instrumented geometry baseline."""
from pathlib import Path
import hashlib,json,os,re,sys
import h5py
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'geometry-89288ced6-20261129'
OUT=ROOT/'analysis/results/geometry-profile'
sys.path.insert(0,str(ROOT/'analysis'))
from read_timing import read_run_timing
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def final_particles(path):
    with h5py.File(str(path),'r')as f:
        g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
        ids=g['id'][:];order=np.argsort(ids)
        assert len(ids)==131072 and len(np.unique(ids))==131072
        data={n:np.asarray(g[n][:],dtype=float)[order]for n in ['x','y','z','px','py','pz']}
        assert all(np.isfinite(v).all()for v in data.values())
        return ids[order],data,float(np.ravel(g.attrs['TIME'])[0])


def statistics(path):
    text=path.read_text();cols=re.findall(r'&column\s+(.*?)&end',text,re.S)
    names=[re.search(r'name\s*=\s*([^,\s]+)',c)[1].strip('"')for c in cols]
    end=re.search(r'&data\s+.*?&end',text,re.S).end();rows=[]
    for line in text[end:].strip().splitlines():
        fields=line.split()
        if len(fields)==len(names):
            try:rows.append([float(v)for v in fields])
            except ValueError:continue
    frame=pd.DataFrame(rows,columns=names)
    assert len(frame)>0 and np.isfinite(frame.to_numpy()).all()
    assert frame.numParticles.eq(131072).all()
    return frame


def main():
    current=json.loads((ROOT/'smoke-validation.json').read_text())
    previous=json.loads((BASE/'smoke-validation.json').read_text())
    assert current['status']==previous['status']=='PASS'
    assert current['tolerances']==previous['tolerances']
    assert previous['source_fingerprint']=='8d178f03d8602bb28a2fedb71dc1291464146d5f963658508ee2d50bc1848728'
    newreq=json.loads((ROOT/'baseline-request.json').read_text())
    oldreq=json.loads((BASE/'baseline-request.json').read_text())
    assert newreq['inputs']==oldreq['inputs']
    report=dict(status='RUNNING',analysis_job=os.getenv('SLURM_JOB_ID'),
        source_fingerprint=current['source_fingerprint'],binary_sha256=current['binary_sha256'],
        baseline_source_fingerprint=previous['source_fingerprint'],baseline_binary_sha256=previous['binary_sha256'],
        baseline_smoke_summary_sha256=sha(BASE/'smoke-validation.json'),timing=[],beam=[],particles=[],statistics=[])
    timer_names={'hierarchy':'2D5 Hierarchy','geometry':'2D5 Geometry','solver':'2D5 Solve','main':'mainTimer'}
    for e,j in zip([50,70,90],sys.argv[1:]):
        case=next(c for c in current['cases']if c['emittance']==e);assert str(case['job'])==j
        oldcase=next(c for c in previous['cases']if c['emittance']==e)
        run=ROOT/('emittance-%s/outputs/smok-%s'%(e,j))
        oldrun=BASE/('emittance-%s/outputs/smok-%s'%(e,oldcase['job']))
        new=read_run_timing(run);old=read_run_timing(oldrun)
        assert new['nominal_turns']==old['nominal_turns'] and new['ranks']==old['ranks']==2
        row=dict(emittance=e,job=int(j),baseline_job=oldcase['job'],macroparticles=131072,steps=22854,
                 nominal_turns=new['nominal_turns'])
        for key,name in timer_names.items():
            a=old['timers'][name]['wall_max_s']/old['nominal_turns']
            b=new['timers'][name]['wall_max_s']/new['nominal_turns']
            assert a>0 and b>0
            row.update({key+'_baseline_s_per_turn':a,key+'_optimised_s_per_turn':b,
                        key+'_speedup':a/b,key+'_time_change_percent':100*(b/a-1)})
        report['timing'].append(row)
        for metric,v in case['turn1_longitudinal'].items():
            oldvalue=oldcase['turn1_longitudinal'][metric]
            report['beam'].append(dict(emittance=e,group='turn1_longitudinal',metric=metric,
                                       baseline=oldvalue,optimised=v,delta=v-oldvalue))
        for gap in case['rf_gaps']:
            oldgap=next(v for v in oldcase['rf_gaps']if v['gap']==gap['gap'])
            for metric in ['fitted_voltage_kV','standard_error_kV','phase_mean_rad','phase_sigma_rad','fit_R_squared']:
                a=oldgap[metric];b=gap[metric]
                report['beam'].append(dict(emittance=e,group='rf_gap_%s'%gap['gap'],metric=metric,
                                           baseline=a,optimised=b,delta=b-a))
        ids,a,t=final_particles(oldrun/'benchmark.h5');newids,b,newt=final_particles(run/'benchmark.h5')
        assert np.array_equal(ids,newids)and t==newt
        for name in a:
            difference=b[name]-a[name];scale=float(np.std(a[name]))
            rms=float(np.sqrt(np.mean(difference*difference)))
            report['particles'].append(dict(emittance=e,coordinate=name,matched_particles=len(ids),
                exact_equal=bool(np.array_equal(a[name],b[name])),baseline_std_native_units=scale,
                rms_difference_native_units=rms,p95_abs_difference_native_units=float(np.quantile(abs(difference),.95)),
                max_abs_difference_native_units=float(abs(difference).max()),
                rms_difference_over_baseline_std=rms/scale if scale>0 else None))
        a=statistics(oldrun/'benchmark.stat');b=statistics(run/'benchmark.stat')
        assert list(a.columns)==list(b.columns)and len(a)==len(b)
        if 't'in a:assert np.array_equal(a.t.to_numpy(),b.t.to_numpy())
        for name in a:
            delta=b[name].to_numpy()-a[name].to_numpy();scale=float(abs(a[name]).max())
            maximum=float(abs(delta).max())
            report['statistics'].append(dict(emittance=e,metric=name,samples=len(a),
                max_abs_difference_native_units=maximum,rms_difference_native_units=float(np.sqrt(np.mean(delta*delta))),
                baseline_max_abs=scale,max_abs_difference_over_baseline_max=maximum/scale if scale>0 else None))
    assert len(report['timing'])==3 and len(report['particles'])==18
    for key,file in [('timing','timing-comparison.csv'),('beam','beam-diagnostic-comparison.csv'),
                     ('particles','matched-particle-comparison.csv'),('statistics','statistics-comparison.csv')]:
        pd.DataFrame(report[key]).to_csv(OUT/file,index=False)
    f=pd.DataFrame(report['timing'])
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
    fig,axes=plt.subplots(2,2,figsize=(10,6.5),constrained_layout=True)
    for ax,key in zip(axes.flat,['hierarchy','geometry','solver','main']):
        for i,(suffix,label,color)in enumerate([('baseline','Instrumented baseline','#777777'),('optimised','Optimised','#3465a4')]):
            values=f[key+'_'+suffix+'_s_per_turn'].to_numpy();mean=values.mean()
            ax.barh(i,mean,color=color);ax.errorbar(mean,i,xerr=[[mean-values.min()],[values.max()-mean]],color='black',capsize=3)
            ax.text(mean+.015*max(f[key+'_baseline_s_per_turn']),i,'%.2f'%mean,va='center')
        ax.set_yticks([0,1],['Baseline','Optimised']);ax.invert_yaxis();ax.set_xlim(0,ax.get_xlim()[1]*1.16)
        ax.set_xlabel('Wall maximum per nominal turn [s]');ax.set_title(timer_names[key]);ax.spines[['top','right']].set_visible(False)
    fig.suptitle('Same PRAB 1.25-turn inputs and two-rank/two-GPU allocation\nMeans and ranges across 50, 70 and 90 π mm mrad')
    for ext in ['png','pdf']:fig.savefig(OUT/('baseline-comparison.'+ext))
    plt.close(fig)
    report.update(status='PASS',interpretation='Same five timers, frozen inputs, hardware allocation and short smoke diagnostics. Single runs per case; speed ratios are measured comparisons, not repeated-run confidence intervals.',
        beam_comparison_scope='Unchanged RF/retention/longitudinal gates plus quantitative differences; no new numerical tolerances or cross-build acceptance thresholds were introduced.',
        caveats=['Native timers include startup and diagnostics; geometry timers include the first physical solve.',
                 'Projection and tree min/max arithmetic are unchanged; ordered host prefix preserves addition order.',
                 'Matched particle coordinate differences use native HDF5 units. Deposit atomics can produce roundoff differences.'])
    (OUT/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    lines=['# Ordered-prefix / parallel-level optimisation versus instrumented baseline','',
        '| Emittance | Hierarchy baseline → new (s/turn) | Geometry baseline → new | Solver baseline → new | Total baseline → new |',
        '|---:|---:|---:|---:|---:|']
    for row in report['timing']:
        lines.append('| %d | %s |'%(row['emittance'],' | '.join('%.3f → %.3f'%(row[k+'_baseline_s_per_turn'],row[k+'_optimised_s_per_turn'])for k in ['hierarchy','geometry','solver','main'])))
    lines+=['','All unchanged RF/retention/longitudinal gates passed; all131072 IDs matched at the final identical time.',
        'Full particle-by-ID and statistics-series differences are in the supporting CSV/JSON files.',
        report['interpretation'],report['beam_comparison_scope']]
    (OUT/'COMPARISON.md').write_text('\n'.join(lines)+'\n')
    files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
    (OUT/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(OUT))for p in files))
    print((OUT/'COMPARISON.md').read_text());print('OPTIMISATION COMPARISON PASS',flush=True)


if __name__=='__main__':main()
