#!/usr/bin/env python3
"""Validate only the requested 50 case after its one-rank, one-GPU tracking."""
from pathlib import Path
import json,os,sys,traceback,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'analysis'))
from validate_rf_smokes import case_check,immutable,TOLERANCES
from read_timing import read_run_timing

job=int(sys.argv[1]);out=ROOT/('analysis/results/one-gpu-50-%s'%job);out.mkdir(parents=True,exist_ok=True)
report=dict(status='FAIL',job=job,emittance=50,requested_mpi_ranks=1,requested_gpus=1,tolerances=TOLERANCES)
try:
    request=json.loads((ROOT/'baseline-request.json').read_text());immutable(ROOT,request)
    assert request['binary_sha256']=='2b431d7d5c1536af516df77df537fe13a8728b222961951907ac8524a8195793'
    current=case_check(ROOT,dict(emittance=50,job=job),out)
    run=ROOT/('emittance-50/outputs/smok-%s'%job)
    timing=read_run_timing(run);assert timing['ranks']==1
    baseline=json.loads((ROOT/'smoke-validation.json').read_text())
    previous=next(c for c in baseline['cases']if c['emittance']==50)
    assert previous['job']==24139066 and previous['timing']['ranks']==2
    assert (run/'benchmark.in').read_bytes()==(ROOT/'emittance-50/outputs/smok-24139066/benchmark.in').read_bytes()
    rows=[]
    for name in timing['timers']:
        entry=previous['timing']['timers'].get(name)
        a=entry['wall_max_s']/previous['timing']['nominal_turns']if entry else None
        b=timing['timers'][name]['wall_max_s']/timing['nominal_turns']
        rows.append(dict(timer=name,two_gpu_s_per_turn=a,one_gpu_s_per_turn=b,
                         two_over_one_ratio=a/b if a is not None and b else None))
    beam=[]
    for name,value in current['turn1_longitudinal'].items():
        beam.append(dict(metric=name,two_gpu=previous['turn1_longitudinal'][name],one_gpu=value,
                         delta=value-previous['turn1_longitudinal'][name]))
    report.update(status='PASS',binary_sha256=request['binary_sha256'],result=current,
                  reference_job=24139066,timing_comparison=rows,longitudinal_comparison=beam)
    import pandas as pd
    pd.DataFrame(rows).to_csv(out/'timing-comparison.csv',index=False)
    pd.DataFrame(beam).to_csv(out/'longitudinal-comparison.csv',index=False)
except Exception:
    report['traceback']=traceback.format_exc()
(out/'one-gpu-validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report),flush=True)
raise SystemExit(0 if report['status']=='PASS'else 1)
