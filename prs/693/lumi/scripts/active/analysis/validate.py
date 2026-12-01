#!/usr/bin/env python3
"""Check central analysis against frozen original summaries and input CSV hashes."""
from pathlib import Path
import json,hashlib,py_compile,subprocess
import pandas as pd
import numpy as np
HERE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected=json.loads((HERE/'data/source-csv-sha256.json').read_text())
for rel,digest in expected.items():
    parts=Path(rel).parts
    e=int(parts[0].split('-')[1]) if len(parts)>1 else 50
    assert sha(HERE/'cases'/f'emittance-{e}'/parts[-1])==digest,rel
summary=pd.read_csv(HERE/'results/core-tune-summary.csv');assert len(summary)==6
for e in [50,70,90]:
    old=json.loads((HERE/f'data/pr693-{e}.json').read_text())
    for axis in ['x','y']:
        row=summary[(summary.emittance==e)&(summary.axis==axis)].iloc[0];ref=old['core'][axis]
        assert row.accepted_core==ref['core_accepted']
        for key,original in [('Q_min','minimum'),('Q_median','median'),('Q_max','maximum')]:assert abs(row[key]-ref['core_tunes'][original])<1e-12,(e,axis,key)
    d=pd.read_csv(HERE/'cases'/f'emittance-{e}'/'space-charge-tunes.csv');d=d[d.valid_x]
    slices=pd.read_csv(HERE/f'data/max-depression-slices-{e}.csv');assert len(slices)==48
    for row in slices.itertuples():
        q=d.loc[(d.s_initial_m>=row.s_left_m)&(d.s_initial_m<row.s_right_m),'Qx']
        assert len(q)==row.accepted_particles and abs(q.min()-row.Qx_min)<1e-12
    for ext in ['pdf','png']:assert (HERE/f'figures/opalx-{e}-footprint-hull.{ext}').stat().st_size>1000
for name in ['short-windows.tex','short-paper.tex']:assert (HERE/'generated'/name).is_file()
for p in HERE.glob('*.py'):py_compile.compile(str(p),doraise=True)
for n in ['run.sh','refit.sbatch']:subprocess.run(['bash','-n',str(HERE/n)],check=True)
import tune_analysis,reference,reproduce
subprocess.run(['sha256sum','--check','SHA256SUMS'],cwd=HERE,check=True,stdout=subprocess.DEVNULL)
for e in [50,70,90]:
    assert (HERE/f'emittance-{e}-source-labels.npz').is_file()
    assert not (HERE.parent/f'emittance-{e}'/'source-labels.npz').exists()
report=dict(central_source_label_checksums=True,status='PASS',original_csv_hashes_checked=6,core_axes_checked=6,slice_minima_and_counts_checked=144,plots_checked=6,tables_checked=2,python_compile=True,frequency_module_import=True,bash_syntax=True,raw_refit_jobs_submitted=0,tracking_jobs_submitted=0,script_sha256={p.name:sha(p) for p in HERE.glob('*.py')})
(HERE/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='script_sha256'},indent=2))
