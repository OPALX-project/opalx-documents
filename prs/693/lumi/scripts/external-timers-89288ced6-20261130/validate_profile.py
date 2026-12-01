#!/usr/bin/env python3
"""Unchanged RF/retention gates, quantitative diagnostics and native cost ranking."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,traceback
ROOT=Path(__file__).resolve().parent;BASE=ROOT.parent/'hierarchy-opt-89288ced6-20261129'
sys.path[:0]=[str(ROOT/'analysis'),str(ROOT/'src/tools')]
from validate_rf_smokes import case_check,immutable,TOLERANCES
from analyse_external_fields import read_timing as read_stages
import numpy as np
import pandas as pd
import h5py

job=int(sys.argv[1]);OUT=ROOT/('analysis/results/external-fields-50-%s'%job);OUT.mkdir(parents=True,exist_ok=True)
report=dict(status='FAIL',job=job,emittance=50,ranks=1,gpus=1,profiling_environment='OPALX_PROFILE_EXTERNAL_FIELDS=1',tolerances=TOLERANCES)
try:
    request=json.loads((ROOT/'baseline-request.json').read_text());immutable(ROOT,request)
    current=case_check(ROOT,dict(emittance=50,job=job),OUT)
    run=ROOT/('emittance-50/outputs/smok-%s'%job)
    oldrun=BASE/'emittance-50/outputs/smok-24140990'
    old=json.loads((BASE/'analysis/results/one-gpu-50-24140990/one-gpu-validation.json').read_text())
    assert old['status']=='PASS'and old['result']['timing']['ranks']==1
    assert (run/'benchmark.in').read_bytes()==(oldrun/'benchmark.in').read_bytes()
    assert (run/'case.json').read_bytes()==(oldrun/'case.json').read_bytes()
    log=(run/'run.log').read_text()
    assert 'External-field profiling enabled:'in log
    timing=current['timing'];assert timing['ranks']==1
    stages=read_stages(run/'timing.dat');turns=timing['nominal_turns']
    assert turns==old['result']['timing']['nominal_turns']
    for name in ['Ext field pass','Ext monitor pass','Ext candidates','Ext FFA zero','Ext FFA nonzero','Ext FFA fringe']:
        assert stages[name]['wall_max_s']>0,name
    subprocess.run([sys.executable,str(ROOT/'src/tools/analyse_external_fields.py'),str(run/'timing.dat'),'--out',str(OUT/'ranking')],check=True)
    differences=[]
    for metric,value in current['turn1_longitudinal'].items():
        a=old['result']['turn1_longitudinal'][metric]
        differences.append(dict(group='turn1_longitudinal',metric=metric,clean=a,profile=value,delta=value-a))
    for gap in current['rf_gaps']:
        ref=old['result']['rf_gaps'][gap['gap']]
        for metric in ['fitted_voltage_kV','standard_error_kV','phase_mean_rad','phase_sigma_rad','fit_R_squared']:
            value=gap[metric];a=ref[metric]
            differences.append(dict(group='rf_gap_%s'%gap['gap'],metric=metric,clean=a,profile=value,delta=value-a))
    def particles(path):
        with h5py.File(str(path),'r')as f:
            g=f[max(f,key=lambda key:int(key.split('#')[-1]))];ids=g['id'][:];order=np.argsort(ids)
            assert np.array_equal(ids[order],np.arange(131072))
            return {k:g[k][:][order]for k in ['x','y','z','px','py','pz']},float(np.ravel(g.attrs['TIME'])[0])
    a,t=particles(oldrun/'benchmark.h5');b,newt=particles(run/'benchmark.h5');assert t==newt
    matched=[]
    for key in a:
        scale=float(np.std(a[key]));delta=b[key]-a[key];rms=float(np.sqrt(np.mean(delta*delta)))
        matched.append(dict(coordinate=key,matched_particles=len(delta),reference_std_native_units=scale,
            profile_std_native_units=float(np.std(b[key])),std_relative_change=float(np.std(b[key])/scale-1)if scale else None,
            rms_delta_native_units=rms,rms_delta_over_reference_std=rms/scale if scale else None,
            max_abs_delta_native_units=float(np.max(np.abs(delta)))))
    pd.DataFrame(differences).to_csv(OUT/'beam-comparison.csv',index=False)
    pd.DataFrame(matched).to_csv(OUT/'matched-particle-comparison.csv',index=False)
    pd.DataFrame([dict(timer=k,**v,s_per_nominal_turn=v['wall_max_s']/turns)for k,v in stages.items()]).to_csv(OUT/'all-timers.csv',index=False)
    report.update(status='PASS',result=current,binary_sha256=request['binary_sha256'],source_fingerprint=request['source_fingerprint'],
        reference_job=24140990,reference_binary_sha256=old['binary_sha256'],reference_timing=old['result']['timing'],
        beam_comparison=differences,matched_particles=matched,
        matching='Both runs use one rank and identical FROMFILE rows; raw IDs have the same meaning.',
        caveat='Completed-device profiling introduces fences; runtime versus clean run is overhead, not an optimization speedup. Quantitative particle differences have no newly introduced acceptance tolerance.')
except Exception:
    report['traceback']=traceback.format_exc()
(OUT/'profile-validation.json').write_text(json.dumps(report,indent=2)+'\n')
files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
(OUT/'SHA256SUMS').write_text(''.join('%s  %s\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(OUT))for p in files))
print(json.dumps(dict(status=report['status'],job=job,file=str(OUT/'profile-validation.json'))),flush=True)
raise SystemExit(0 if report['status']=='PASS'else 1)
