"""Check extrema/cohort comparability and package the completed RF analysis."""
from pathlib import Path
import json, shutil, subprocess
import numpy as np
import pandas as pd
from validate_rf_smokes import digest

b=Path('/flash/project_465002453/2d5-PRAB-PAPER');a=b/'analysis'
out=a/'results/rf-production-60kv-20261127';oldroot=a/'results/production-f8ac63538915'
r=json.loads((out/'comparison-summary.json').read_text());assert r['status']=='PASS'
oldmeta=json.loads((oldroot/'comparison-summary.json').read_text())
assert oldmeta['status']=='PASS' and oldmeta['source_head']==r['source_head']
assert oldmeta['binary_sha256']==r['binary_sha256']
for name,sha in r['analysis_source_sha256'].items():assert digest(a/name)==sha,name
assert digest(oldroot/'paper-comparison.csv')==r['comparison_source_sha256']['previous_no_RF']
checks=[];extrema=[]
for case in r['diagnostics']:
    e=case['emittance'];folder=out/('emittance-%s'%e)
    new=pd.read_csv(folder/'particle-tunes.csv.gz')
    old=pd.read_csv(oldroot/('emittance-%s'%e)/'space-charge-tunes.csv')
    paired=new[['id','source_row','s_initial_m']].merge(old[['id','source_row','s_initial_m']],on='id',suffixes=('_rf','_old'),validate='one_to_one')
    assert len(paired)==131072 and (paired.source_row_rf==paired.source_row_old).all()
    assert abs(paired.s_initial_m_rf-paired.s_initial_m_old).max()<1e-12
    for axis,q0 in zip(['x','y'],r['bare_tunes']):
        n=new.loc[(abs(new.s_initial_m)<.15)&new['valid_'+axis]]
        o=old.loc[(abs(old.s_initial_m)<.15)&old['valid_'+axis]]
        shared=np.intersect1d(n.id,o.id)
        ns=n.loc[n.id.isin(shared)];os=o.loc[o.id.isin(shared)]
        item=dict(emittance=e,plane=axis,RF_accepted=len(n),previous_accepted=len(o),shared_accepted=len(shared),
                  RF_shared_maximum_shift=float(ns['Q'+axis].min()-q0),
                  previous_shared_maximum_shift=float(os['Q'+axis].min()-q0))
        for mode,frame in [('RF',n),('previous',o)]:
            for name,fraction in [('min',0),('p001',.001),('p01',.01),('p05',.05)]:
                item[mode+'_'+name+'_deltaQ']=float(frame['Q'+axis].quantile(fraction)-q0)
        checks.append(item)
        win=n.loc[n['Q'+axis].idxmin()];previous=old.loc[old.id==win.id].iloc[0]
        extrema.append(dict(emittance=e,plane=axis,id=int(win.id),Q=float(win['Q'+axis]),
            coherence=float(win['coherence_'+axis]),phase_Q=float(win['phase_Q'+axis]),
            early_4turn_Q=float(win['early_Q'+axis]),late_4turn_Q=float(win['late_Q'+axis]),
            fixed_energy_reference_Q=float(win['fixed_Q'+axis]),Jx_over_eps=float(win.Jx_over_eps),
            Jy_over_eps=float(win.Jy_over_eps),previous_same_particle_Q=float(previous['Q'+axis]),
            previous_same_particle_valid=bool(previous['valid_'+axis])))
    run=b/('emittance-%s/outputs/prod-%s'%(e,case['job']))
    for source,name in [('timing.dat','native-timing.dat'),('case.json','native-case.json'),('benchmark.in','native-input.in')]:
        shutil.copyfile(str(run/source),str(folder/name))
pd.DataFrame(checks).to_csv(out/'cohort-and-tail-checks.csv',index=False)
(out/'extreme-particle-fit-checks.json').write_text(json.dumps(extrema,indent=2)+'\n')
data=out/'source-data';data.mkdir(exist_ok=True)
for name in ['zhou-fig6-digitized-hulls.csv','zhou-fig6-hull-provenance.json']:
    source=a/'data'/name
    if source.exists():shutil.copyfile(str(source),str(data/name))
for name in ['analyze_rf_production.py','analyze_rf_production.sbatch','finalize_rf_comparison.py']:
    shutil.copyfile(str(a/name),str(out/name))
shutil.copyfile(str(a/'rf-production-analysis-request-20261127.json'),str(out/'analysis-request.json'))
(out/'README.md').open('a').write('\nAdditional checks confirm unchanged particle IDs/source rows/initial s; matched accepted-ID cohort and low-tail quantiles are in cohort-and-tail-checks.csv. The primary result remains the maximum, with the original quality thresholds. Extreme-particle coherence, phase fits, four-turn subwindows and fixed-energy-reference sensitivity are recorded separately. Old and RF runs use the exact same binary hash.\n\nReproduce on LUMI: PYTHONPATH="$base/analysis:$base/analysis/python-deps" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 ~/.venv-h6/bin/python "$base/analysis/analyze_rf_production.py" --base "$base", where base=/flash/project_465002453/2d5-PRAB-PAPER; use the supplied batch script on small-g.\n')
manifest=out/'SHA256SUMS'
files=sorted(p for p in out.rglob('*') if p.is_file() and p!=manifest)
manifest.write_text(''.join('%s  %s\n'%(digest(p),p.relative_to(out))for p in files))
subprocess.run(['sha256sum','--check',manifest.name],cwd=str(out),check=True,stdout=subprocess.DEVNULL)
print('Verified packaged output files',len(files),flush=True)
print(pd.DataFrame(checks).to_string(index=False),flush=True)
print(json.dumps(extrema,indent=2),flush=True)
