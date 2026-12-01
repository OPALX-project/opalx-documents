from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130');TASK=ROOT/'post-skip-profile-20261130'
if(TASK/'jobs.json').exists():
 print((TASK/'jobs.json').read_text());sys.exit(0)
for root in [ROOT,TASK]:
 subprocess.run(['sha256sum','--check','workflow.sha256'],cwd=str(root),stdout=subprocess.DEVNULL,check=True)
subprocess.run(['sha256sum','--check','inputs.sha256'],cwd=str(ROOT),stdout=subprocess.DEVNULL,check=True)
request=json.loads((TASK/'request.json').read_text());build=json.loads((ROOT/'build-validation.json').read_text());clean=json.loads((ROOT/'analysis/results/field-skips-50-24146147/skip-validation.json').read_text())
assert build['status']==clean['status']=='PASS'
for key in ['binary_sha256','source_fingerprint']:assert build[key]==request[key]==clean[key]
assert hashlib.sha256((ROOT/'bin/opalx').read_bytes()).hexdigest()==request['binary_sha256']
jid=subprocess.check_output(['sbatch','--parsable',str(TASK/'run.sbatch')],universal_newlines=True).strip();assert jid.isdigit(),jid
jobs=dict(request,profile_job=int(jid));(TASK/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');print(json.dumps(jobs))
