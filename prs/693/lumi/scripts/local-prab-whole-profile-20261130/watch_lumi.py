from pathlib import Path
import json,subprocess,time
R=Path(__file__).resolve().parent
REMOTE='''from pathlib import Path
import json,re,subprocess
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/whole-profile-89288ced6-20261130')
j=json.loads((r/'jobs.json').read_text());ids=','.join(str(j[k])for k in ['build_job','profile_job','clean_job'])
d=dict(j)
d['queue']=subprocess.check_output(['squeue','-j',ids,'-h','-o','%i|%T|%M|%R'],universal_newlines=True).strip()
d['accounting']=subprocess.check_output(['sacct','-X','-j',ids,'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed'],universal_newlines=True).strip()
d['state']='WAITING'
b=r/'build-validation.json'
if b.exists():d['build_status']=json.loads(b.read_text())['status']
logs=list((r/'build-validation').glob('*/run.log'));d['test_logs']=len(logs)
compilelog=r/('logs/compile-%s.log'%j['build_job'])
if compilelog.exists():
 text=compilelog.read_text();d['compile_tail']=text.splitlines()[-4:];d['state']='BUILDING'
if logs and not b.exists():d['state']='TESTING'
if b.exists():d['state']='RUNNING'
for kind in ['profile','clean']:
 job=j[kind+'_job'];run=r/('emittance-50/outputs/smok-%s'%job);log=run/'run.log'
 if log.exists():
  with log.open('rb')as f:
   f.seek(max(0,log.stat().st_size-131072));tail=f.read().decode(errors='replace')
  steps=re.findall(r'Step\\s+(\\d+)',tail)
  if steps:d[kind+'_step']=int(steps[-1])
  if(run/'COMPLETED').exists():d[kind+'_tracked']=True
 report=r/('analysis/results/whole-profile-50-%s/profile-validation.json'%job)
 if report.exists():d[kind+'_validation']=json.loads(report.read_text())['status']
if any(v in d['accounting']for v in ['FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY','NODE_FAIL']):d['state']='FAILED'
if d.get('profile_validation')=='PASS'and d.get('clean_validation')=='PASS'and all(str(j[k])+'|COMPLETED|0:0|'in d['accounting']for k in ['build_job','profile_job','clean_job']):d['state']='COMPLETE'
print(json.dumps(d))
'''
while True:
 try:
  p=subprocess.run(['ssh','-o','ControlPath=/tmp/prab-whole-profile-%C','-o','BatchMode=yes','lumi','python3 -'],input=REMOTE,text=True,capture_output=True,timeout=55,check=True)
  d=json.loads(p.stdout.strip().splitlines()[-1]);(R/'progress.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d),flush=True)
  if d['state']in ['FAILED','COMPLETE']:break
 except Exception as exc:print(str(exc),flush=True)
 time.sleep(30)
