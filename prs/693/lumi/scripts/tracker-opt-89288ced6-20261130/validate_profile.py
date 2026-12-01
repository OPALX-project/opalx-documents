#!/usr/bin/env python3
"""Clean timing comparison and unchanged beam gates for the skip benchmark."""
from pathlib import Path
import hashlib,json,re,sys,traceback
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'whole-profile-89288ced6-20261130'
sys.path[:0]=[str(ROOT/'analysis'),str(ROOT/'src/tools')]
from analyse_external_fields import read_timing as read_stages
import subprocess
from validate_rf_smokes import case_check,immutable,TOLERANCES
import numpy as np
import pandas as pd
import h5py

job=int(sys.argv[1]);OUT=ROOT/('analysis/results/tracker-opt-50-%s'%job);OUT.mkdir(parents=True,exist_ok=True)
report=dict(status='FAIL',job=job,emittance=50,ranks=1,gpus=1,profiling=(sys.argv[2]=='1'),tolerances=TOLERANCES)

def particles(path):
    with h5py.File(str(path),'r')as f:
        g=f[max(f,key=lambda key:int(key.split('#')[-1]))];ids=g['id'][:];order=np.argsort(ids)
        assert np.array_equal(ids[order],np.arange(131072))
        return {k:g[k][:][order]for k in ['x','y','z','px','py','pz']},float(np.ravel(g.attrs['TIME'])[0])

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

try:
    request=json.loads((ROOT/'baseline-request.json').read_text());immutable(ROOT,request)
    current=case_check(ROOT,dict(emittance=50,job=job),OUT)
    run=ROOT/('emittance-50/outputs/smok-%s'%job);refjob=24150282 if report['profiling'] else 24150636;oldrun=BASE/('emittance-50/outputs/smok-%s'%refjob)
    old=json.loads((BASE/('analysis/results/whole-profile-50-%s/profile-validation.json'%refjob)).read_text())
    assert old['status']=='PASS'and old['result']['timing']['ranks']==1
    for name in ['benchmark.in','case.json']:assert (run/name).read_bytes()==(oldrun/name).read_bytes()
    if report['profiling']:
        assert 'External-field profiling enabled:'in(run/'run.log').read_text()
        assert 'Tracking profiling enabled:'in(run/'run.log').read_text()
    assert old['profiling']==report['profiling'] and old['source_fingerprint']=='3a7710b4161d0b42cd038a554eae33d270ccbd36a15ccfadb913c90f07545073'
    timing=current['timing'];assert timing['ranks']==1
    stages=timing['timers']
    if report['profiling']:
        for name in ['Ext field pass','Ext FFA fringe','Trk loop','Trk step','Trk space charge','Trk external','Trk reference','Trk apertures','Trk probes','Trk output','Probe kernel','Probe copy','Apt mark','Psn batch reset','Plan tail']:
            assert stages[name]['wall_max_s']>0,name
        for name in ['Ext FFA zero','Ext monitor pass','Trk boundary','Apt frames','Psn reset']:
            assert stages[name]['wall_max_s']==0,name
        subprocess.run([sys.executable,str(ROOT/'src/tools/analyse_external_fields.py'),str(run/'timing.dat'),'--out',str(OUT/'ranking')],check=True)
    else:
        assert not any(k.startswith(('Trk ','Psn ','Probe ','Plan ','Apt ','Out ','Ref ','Ext ')) for k in stages)
    pd.DataFrame([dict(timer=k,**v,s_per_nominal_turn=v['wall_max_s']/timing['nominal_turns'])for k,v in stages.items()]).to_csv(OUT/'all-timers.csv',index=False)
    previous=old['result'];assert timing['nominal_turns']==previous['timing']['nominal_turns']
    timer_rows=[]
    for name,entry in timing['timers'].items():
        if name not in previous['timing']['timers']:continue
        a=previous['timing']['timers'][name]['wall_max_s']/timing['nominal_turns']
        b=entry['wall_max_s']/timing['nominal_turns']
        timer_rows.append(dict(timer=name,baseline_profile_s_per_turn=a,profile_s_per_turn=b,
            speedup=a/b if b else None,time_change_percent=100*(b/a-1)if a else None))
    beam=[]
    for metric,value in current['turn1_longitudinal'].items():
        a=previous['turn1_longitudinal'][metric]
        beam.append(dict(group='turn1_longitudinal',metric=metric,baseline=a,reuse=value,delta=value-a))
    for gap in current['rf_gaps']:
        ref=previous['rf_gaps'][gap['gap']]
        for metric in ['fitted_voltage_kV','standard_error_kV','phase_mean_rad','phase_sigma_rad','fit_R_squared']:
            value=gap[metric];a=ref[metric]
            beam.append(dict(group='rf_gap_%s'%gap['gap'],metric=metric,baseline=a,reuse=value,delta=value-a))
    a,t=particles(oldrun/'benchmark.h5');b,newt=particles(run/'benchmark.h5');assert t==newt
    matched=[]
    for key in a:
        scale=float(np.std(a[key]));delta=b[key]-a[key];rms=float(np.sqrt(np.mean(delta*delta)))
        matched.append(dict(coordinate=key,matched_particles=len(delta),reference_std_native_units=scale,
            profile_std_native_units=float(np.std(b[key])),std_relative_change=float(np.std(b[key])/scale-1)if scale else None,
            rms_delta_native_units=rms,rms_delta_over_reference_std=rms/scale if scale else None,
            max_abs_delta_native_units=float(np.max(np.abs(delta)))))
    a=statistics(oldrun/'benchmark.stat');b=statistics(run/'benchmark.stat')
    assert list(a.columns)==list(b.columns)and len(a)==len(b)
    assert np.array_equal(a.t.to_numpy(),b.t.to_numpy())
    stats=[]
    for name in a:
        delta=b[name].to_numpy()-a[name].to_numpy();scale=float(abs(a[name]).max());maximum=float(abs(delta).max())
        stats.append(dict(metric=name,samples=len(a),baseline_max_abs=scale,max_abs_delta_native_units=maximum,
            rms_delta_native_units=float(np.sqrt(np.mean(delta*delta))),max_abs_delta_over_baseline_max=maximum/scale if scale else None))
    for name,data in [('timing-comparison',timer_rows),('beam-comparison',beam),('matched-particle-comparison',matched),('statistics-comparison',stats)]:
        pd.DataFrame(data).to_csv(OUT/(name+'.csv'),index=False)
    report.update(status='PASS',result=current,binary_sha256=request['binary_sha256'],source_fingerprint=request['source_fingerprint'],
        reference_job=refjob,reference_binary_sha256=old['binary_sha256'],reference_timing=previous['timing'],
        timing_comparison=timer_rows,beam_comparison=beam,matched_particles=matched,statistics_comparison=stats,
        matching='Both runs use one rank and identical FROMFILE rows; IDs identify the same physical particles.',
        caveats=['Matched profiling modes and unchanged inputs; single short runs on different nodes do not establish uncertainty.',
                 'Native mainTimer includes startup/warmup; external legacy timer can shift asynchronous attribution after skips.',
                 'Aperture round trips removed; quantitative beam differences are reported with existing engineering gates unchanged.'])
except Exception:report['traceback']=traceback.format_exc()
(OUT/'profile-validation.json').write_text(json.dumps(report,indent=2)+'\n')
files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
(OUT/'SHA256SUMS').write_text(''.join('%s  %s\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(OUT))for p in files))
print(json.dumps(dict(status=report['status'],job=job,file=str(OUT/'profile-validation.json'))),flush=True)
raise SystemExit(0 if report['status']=='PASS'else 1)
