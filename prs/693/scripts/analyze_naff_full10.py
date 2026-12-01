#!/usr/bin/env python3
"""DBA nafflib refit of all six completed PRAB full-run trajectory records.

Only post-processing changes. Retain complex signals, arithmetic mean removal,
signed Q=-8*f, record lengths and acceptance thresholds from the custom fit.
The library supplies its own Hann order-2 window and frequency search. Evaluate
acceptance coherence with the previous sin^4 window for a controlled comparison;
also retain the library-window coherence as a diagnostic, without changing cuts.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-naff-mpl')
import sys,json,time,hashlib,shutil,traceback,warnings,importlib.metadata as metadata
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import nafflib
from nafflib.windowing import hann
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
import analyze_full10 as previous
from tune_analysis import signals,frequency,reference_functions
from validate_rf_smokes import digest

B=Path('/flash/project_465002453/2d5-PRAB-PAPER');A=B/'analysis'
OLD=A/'results/rf-full10-20261128';O=A/'results/naff-full10-20261128'
Q0=previous.Q0
CURRENT={};POOL=None


def estimate_batch(z):
    values=[];events=[]
    for i,signal in enumerate(z):
        try:
            with warnings.catch_warnings(record=True)as caught:
                warnings.simplefilter('always')
                f=float(nafflib.tune(signal,window_order=2,window_type='hann'))
            values.append(f)
            events.extend(dict(index=i,type='warning',message=str(w.message))for w in caught)
        except Exception as exc:
            values.append(np.nan);events.append(dict(index=i,type='exception',message=repr(exc)))
    return np.asarray(values),events


def sanity():
    rows=[]
    for n in [79,80,81]:
        for q in [2.28,2.71,3.23]:
            j=np.arange(n);z=.002+.003j+np.exp(-2j*np.pi*q*j/8+.4j)
            z=z-z.mean()
            f=float(nafflib.tune(z,window_order=2,window_type='hann'))
            assert abs(-8*f-q)<1e-5,(n,q,f)
            rows.append(dict(n=n,Q=q,extracted_Q=-8*f,error=-8*f-q))
    # Simulate independent workers using the exact same public library call.
    z=np.array([np.exp(-2j*np.pi*2.731*np.arange(80)/8+.7j)]*3)
    serial,_=estimate_batch(z)
    parallel,_=POOL.submit(estimate_batch,z).result()
    assert np.array_equal(serial,parallel)
    return dict(status='PASS',synthetic=rows,serial_worker_max_difference=float(np.max(abs(serial-parallel))))


def fit_all_naff(raw,functions,p0):
    ids,starts,counts=np.unique(raw['id'],return_index=True,return_counts=True)
    same=raw['id'][1:]==raw['id'][:-1]
    steps=(raw['station'][1:].astype(int)-raw['station'][:-1].astype(int))%8
    assert not np.any(same&((steps!=1)|(np.diff(raw['time'])<=0)))
    assert counts.min()>=79 and counts.max()<=81
    result={'id':ids,'n_crossings':counts};events=[];serial_checks=[]
    for key in ['Qx','Qy','coherence_x','coherence_y','phase_Qx','phase_Qy','library_coherence_x','library_coherence_y']:
        result[key]=np.full(len(ids),np.nan)
    for n in np.unique(counts):
        selected=np.flatnonzero(counts==n)
        print('NAFF group N=%s: %s particles'%(n,len(selected)),flush=True)
        j=np.arange(n);t=j-(n-1)/2.;window=np.sin(np.pi*j/(n-1))**4;library_window=hann(j,order=2)
        # Submit bounded batches to prevent accumulation of all signal arrays.
        for begin in range(0,len(selected),6144):
            pending=[]
            for first in range(begin,min(begin+6144,len(selected)),512):
                loc=selected[first:first+512]
                block=raw[starts[loc,None]+j]
                x,y=signals(block,functions,p0)
                for axis,z in [('x',x),('y',y)]:
                    centered=z-z.mean(axis=1,keepdims=True)
                    pending.append((loc,axis,centered,POOL.submit(estimate_batch,centered)))
            for loc,axis,z,future in pending:
                f,notes=future.result();q=-8*f
                result['Q'+axis][loc]=q
                result['phase_Q'+axis][loc]=-8*np.sum(np.unwrap(np.angle(z),axis=1)*t,axis=1)/(2*np.pi*np.sum(t*t))
                for w,name in [(window,'coherence_'),(library_window,'library_coherence_')]:
                    weighted=z*w;denom=np.sum(abs(weighted),axis=1)
                    amp=abs(np.sum(weighted*np.exp(-2j*np.pi*f[:,None]*j),axis=1))
                    result[name+axis][loc]=np.divide(amp,denom,out=np.zeros_like(amp),where=denom>0)
                events.extend(dict(id=int(ids[loc[v['index']]]),axis=axis,**v)for v in notes)
                if len(serial_checks)<8:
                    direct=float(nafflib.tune(z[0],window_order=2,window_type='hann'))
                    assert direct==f[0]
                    serial_checks.append(dict(id=int(ids[loc[0]]),axis=axis,worker_frequency=float(f[0]),serial_frequency=direct))
    for axis in ['x','y']:
        q=result['Q'+axis]
        result['valid_'+axis]=np.isfinite(q)&(q>16./counts)&(q<4-16./counts)&(result['coherence_'+axis]>.35)&(abs(q-result['phase_Q'+axis])<.05)
    CURRENT['events']=events;CURRENT['serial_checks']=serial_checks
    assert not any(x['type']=='exception'for x in events),events[:5]
    return pd.DataFrame(result)


def compare(mode,e,new,info,functions,p0):
    oldfile=OLD/mode/('emittance-%s'%e)/'particle-tunes.csv.gz'
    old=pd.read_csv(oldfile)
    pair=new.merge(old,on='id',suffixes=('_naff','_custom'),validate='one_to_one')
    assert len(pair)==131072 and np.array_equal(pair.n_crossings_naff,pair.n_crossings_custom)
    assert np.max(abs(pair.s_initial_m_naff-pair.s_initial_m_custom))<1e-12
    assert np.array_equal(pair.source_row_naff,pair.source_row_custom)
    axes=[];tails=[]
    for axis,q0 in zip(['x','y'],Q0):
        q='Q'+axis;v='valid_'+axis
        assert np.max(abs(pair['phase_'+q+'_naff']-pair['phase_'+q+'_custom']))<1e-10
        common=pair[v+'_naff']&pair[v+'_custom'];delta=pair[q+'_naff']-pair[q+'_custom']
        vals=delta[common];core=abs(pair.s_initial_m_naff)<.15;both=pair.loc[core&common]
        win=pair.loc[core&pair[v+'_naff']].sort_values(q+'_naff').iloc[0]
        cw=pair.loc[core&pair[v+'_custom']].sort_values(q+'_custom').iloc[0]
        row=dict(mode=mode,emittance=e,axis=axis,naff_delta_Q=float(win[q+'_naff']-q0),custom_delta_Q=float(cw[q+'_custom']-q0),
            difference=float(win[q+'_naff']-cw[q+'_custom']),naff_id=int(win.id),custom_id=int(cw.id),
            naff_winner_custom_Q=float(win[q+'_custom']),naff_winner_custom_valid=bool(win[v+'_custom']),
            custom_winner_naff_Q=float(cw[q+'_naff']),custom_winner_naff_valid=bool(cw[v+'_naff']),
            common_core=len(both),common_naff_delta_Q=float(both[q+'_naff'].min()-q0),common_custom_delta_Q=float(both[q+'_custom'].min()-q0),
            common_particles=int(common.sum()),new_accepted=int(pair[v+'_naff'].sum()),old_accepted=int(pair[v+'_custom'].sum()),
            gained=int((pair[v+'_naff']&~pair[v+'_custom']).sum()),lost=int((~pair[v+'_naff']&pair[v+'_custom']).sum()),
            paired_median=float(vals.median()),paired_p95_abs=float(np.quantile(abs(vals),.95)),paired_p99_abs=float(np.quantile(abs(vals),.99)),paired_max_abs=float(abs(vals).max()),
            native_window_acceptance_changes=int(((pair['library_coherence_'+axis]>.35)!=(pair['coherence_'+axis+'_naff']>.35)).sum()))
        axes.append(row)
        selected=pair.loc[core&(pair[v+'_naff']|pair[v+'_custom'])].copy()
        selected['absolute_method_difference']=abs(selected[q+'_naff']-selected[q+'_custom'])
        union=pd.concat([selected.nsmallest(8,q+'_naff'),selected.nsmallest(8,q+'_custom'),selected.nlargest(8,'absolute_method_difference')]).drop_duplicates('id')
        union['axis']=axis;tails.append(union)
    folder=O/mode/('emittance-%s'%e)
    pd.concat(tails).to_csv(folder/'extreme-and-disagreement-particles.csv',index=False)
    pair.to_csv(folder/'paired-particle-tunes.csv.gz',index=False)
    info.update(method='nafflib.tune2.1.1, Hannorder2; mean-removed normalized complex signal; signed Q=-8f; unchanged acceptance coherence window/cuts',
        current_fit_sha256=digest(oldfile),events=CURRENT['events'],serial_worker_checks=CURRENT['serial_checks'],paired_comparison=axes)
    (folder/'diagnostics.json').write_text(json.dumps(info,indent=2)+'\n')
    return axes


def figures(report):
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
    hulls=pd.read_csv(A/'data/zhou-fig6-digitized-hulls.csv')
    for row in report['comparison']:
        e=row['emittance']
        rf=pd.read_csv(O/('rf/emittance-%s/particle-tunes.csv.gz'%e))
        off=pd.read_csv(O/('no-rf/emittance-%s/particle-tunes.csv.gz'%e))
        previous.make_figure(e,rf,off,hulls,row['paper_delta_Qx']+3.233)
        # Preserve source filenames as separate NAFF products; labels/caption
        # identify both curves as NAFF, while this table retains all slice minima.
        for suffix in ['pdf','png']:
            (O/('full10-comparison-%s.%s'%(e,suffix))).rename(O/('naff-footprint-%s.%s'%(e,suffix)))
    fig,axes=plt.subplots(1,3,figsize=(11.6,4.4),constrained_layout=True)
    histrows=[]
    edges=np.logspace(-10,0,61)
    for e,ax in zip([50,70,90],axes):
        for mode,color,style in [('rf','#2457a6','-'),('no-rf','#777777','--')]:
            pair=pd.read_csv(O/('%s/emittance-%s/paired-particle-tunes.csv.gz'%(mode,e)))
            for axis in ['x','y']:
                good=pair['valid_'+axis+'_naff']&pair['valid_'+axis+'_custom']
                values=abs(pair.loc[good,'Q'+axis+'_naff']-pair.loc[good,'Q'+axis+'_custom']).to_numpy()
                counts,_=np.histogram(values,bins=edges)
                histrows.extend(dict(emittance=e,mode=mode,axis=axis,left=l,right=h,count=int(c))for l,h,c in zip(edges[:-1],edges[1:],counts))
                ax.stairs(counts,edges,color=color,ls=style if axis=='x'else':',label=('%s, $Q_%s$'%('RF'if mode=='rf'else'No RF',axis)))
        ax.set(xscale='log',yscale='log',xlabel=r'$|Q_{\rm NAFF}-Q_{\rm custom}|$',ylabel='Common accepted particles',title=r'%s $\pi$ mm mrad'%e)
        ax.legend(frameon=False,fontsize=7.5)
    fig.suptitle('Frequency differences on the same accepted particles')
    for ext in ['pdf','png']:fig.savefig(O/('paired-frequency-differences.'+ext))
    pd.DataFrame(histrows).to_csv(O/'paired-frequency-difference-histogram.csv',index=False)
    plt.close(fig)


def main():
    global POOL
    O.mkdir(parents=True,exist_ok=True)
    expected=json.loads((A/'naff-dba-library-hashes.json').read_text());lib=Path(nafflib.__file__).parent.parent
    for name,sha in expected.items():assert digest(lib/name)==sha,name
    assert metadata.version('nafflib')=='2.1.1'
    request=json.loads((A/'rf-smoke-request-20261127.json').read_text());oldrun=json.loads((A/'results/production-f8ac63538915/comparison-summary.json').read_text())
    old=json.loads((OLD/'comparison-summary.json').read_text());assert old['status']=='PASS'and old['binary_sha256']==request['binary_sha256']==digest(request['executable'])
    report=dict(status='FAIL',analysis_job=os.getenv('SLURM_JOB_ID'),window=old['window'],source_head=old['source_head'],binary_sha256=old['binary_sha256'],bare_tunes=Q0.tolist(),
        dependencies={name:metadata.version(name)for name in ['nafflib','numpy','numba','llvmlite','scipy','pandas','h5py','matplotlib']},python=sys.version,
        method='DBA nafflib2.1.1 tune, Hannorder2. Existing mean removal, normalized complex signals, signed Q=-8f, coherence window and acceptance thresholds retained. Native library window used internally.',
        previous_summary_sha256=digest(OLD/'comparison-summary.json'),dba_library_sha256=expected,diagnostics=[],comparison=[],paired_comparison=[],
        sources={n:digest(A/n)for n in ['analyze_naff_full10.py','analyze_full10.py','tune_analysis.py','reference.py','reproduce.py','analyze_rf_production.py','analyze_tunes.py','read_timing.py','validate_rf_smokes.py']})
    start=time.monotonic()
    # Reuse the audited native-run loader, source/count checks and result layout;
    # replace only its fit callback and destination within this Python process.
    previous.O=O;previous.fit_all=fit_all_naff
    try:
        with ProcessPoolExecutor(max_workers=int(os.getenv('NAFF_WORKERS','6')))as POOL:
            report['sanity']=sanity()
            functions,p0,orbit=reference_functions();assert np.max(abs(np.array(orbit['tunes'])-Q0))<1e-7
            for e in [50,70,90]:
                row=next(dict(r)for r in old['comparison']if r['emittance']==e)
                for mode in ['rf','no-rf']:
                    frame,info=previous.read_case(mode,e,request,oldrun,functions,p0)
                    axes=compare(mode,e,frame,info,functions,p0)
                    report['paired_comparison'].extend(axes);report['diagnostics'].append(info)
                    for axis in ['x','y']:
                        key=('RF'if mode=='rf'else'noRF')+'_delta_Q'+axis
                        row['custom_'+key]=row[key];row[key]=info['extremes'][axis]['delta_Q']
                    del frame
                    print('NAFF CASE PASS %s %s'%(mode,e),flush=True)
                    (O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
                report['comparison'].append(row)
        figures(report)
        report['status']='PASS';report['analysis_wall_s']=time.monotonic()-start
    except Exception:
        report['traceback']=traceback.format_exc();(O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n');raise
    pd.DataFrame(report['comparison']).to_csv(O/'naff-comparison.csv',index=False)
    pd.DataFrame(report['paired_comparison']).to_csv(O/'method-comparison.csv',index=False)
    (O/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    shutil.copyfile(A/'analyze_naff_full10.py',O/'analyze_naff_full10.py')
    shutil.copyfile(A/'naff-dba-library-hashes.json',O/'dba-library-hashes.json')
    files=sorted(p for p in O.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
    (O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(digest(p),p.relative_to(O))for p in files))
    print('ALL SIX NAFF FULL-RUN FITS PASS '+str(report['analysis_wall_s']),flush=True)


if __name__=='__main__':main()
