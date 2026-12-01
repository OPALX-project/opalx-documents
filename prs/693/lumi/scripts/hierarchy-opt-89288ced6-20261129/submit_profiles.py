#!/usr/bin/env python3
"""Submit only three authorised short profiles and their validation/analysis."""
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parent
state_path=ROOT/'profile-state.json'
state=json.loads(state_path.read_text())
build=json.loads((ROOT/'build-validation.json').read_text())
source=json.loads((ROOT/'source-provenance.json').read_text())
assert build['status']=='PASS' and len(build['tests'])==5
assert state['local_tests']=='PASS'
assert build['source_fingerprint']==source['source_fingerprint']
assert hashlib.sha256((ROOT/'bin/opalx').read_bytes()).hexdigest()==build['binary_sha256']
state.update(status='PROFILES_RUNNING',binary_sha256=build['binary_sha256'],source_fingerprint=build['source_fingerprint'])

def save():
    temp=state_path.with_suffix('.tmp');temp.write_text(json.dumps(state,indent=2)+'\n');temp.replace(state_path)

for e in ['50','70','90']:
    if e not in state['smokes']:
        job=subprocess.check_output(['sbatch','--parsable','--time=01:00:00','--job-name=prab-hierarchy-'+e,
                                     'run.sbatch',e,'smok'],cwd=str(ROOT),universal_newlines=True).strip().split(';')[0]
        assert job.isdigit();state['smokes'][e]=job;save()
if 'analysis'not in state['gates']:
    ids=[state['smokes'][e]for e in ['50','70','90']]
    job=subprocess.check_output(['sbatch','--parsable','--dependency=afterany:'+':'.join(ids),
                                 'analysis.sbatch']+ids,cwd=str(ROOT),universal_newlines=True).strip().split(';')[0]
    assert job.isdigit();state['gates']['analysis']=job;save()
print(json.dumps(state,indent=2))
