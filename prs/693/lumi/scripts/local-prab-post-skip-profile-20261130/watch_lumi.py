#!/usr/bin/env python3
"""Read-only monitor of this campaign's build and single GPU profile."""
from pathlib import Path
import json,subprocess,time
OUT=Path(__file__).resolve().parent
REMOTE='''
from pathlib import Path
import json,re,subprocess
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130')
j=json.loads((r/'post-skip-profile-20261130/jobs.json').read_text());build=str(j['build_job']);job=str(j['profile_job'])
q=subprocess.check_output(['squeue','-j',build+','+job,'-h','-o','%i|%T|%M|%R'],universal_newlines=True).strip()
d=dict(j,queue=q,state='WAITING')
b=r/'build-validation.json'
if b.exists():d['build']=json.loads(b.read_text())['status']
tests=r/'build-validation';d['test_logs']=len(list(tests.glob('*/run.log')))if tests.exists()else 0
if d.get('build')=='PASS':d['state']='PROFILE_WAITING'
elif (r/('logs/compile-'+build+'.log')).exists():d['state']='COMPILING'
elif (r/('logs/configure-'+build+'.log')).exists():d['state']='CONFIGURING'
if d['test_logs']and d.get('build')!='PASS':d['state']='TESTING'
run=r/('emittance-50/outputs/smok-'+job);log=run/'run.log'
if log.exists():
 with log.open('rb')as f:
  f.seek(max(0,log.stat().st_size-131072));tail=f.read().decode(errors='replace')
 steps=re.findall(r'Step\\s+(\\d+)',tail)
 if steps:d['last_step']=int(steps[-1]);d['steps_requested']=22854;d['state']='TRACKING'
 if(run/'COMPLETED').exists():d['state']='VALIDATING'
report=r/('analysis/results/post-skip-profile-50-'+job+'/profile-validation.json')
if report.exists():
 d['validation']=json.loads(report.read_text())['status'];d['state']='PROFILE_'+d['validation']
accounting=subprocess.check_output(['sacct','-X','-j',build+','+job,'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed'],universal_newlines=True).strip()
d['accounting']=accounting
if any(x in accounting for x in ['FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY','NODE_FAIL']):d['state']='FAILED'
if d.get('validation')=='PASS'and job+'|COMPLETED|0:0|'in accounting:d['state']='COMPLETE'
print(json.dumps(d))
'''
while True:
    try:
        p=subprocess.run(['ssh','-S','/tmp/prab-post-skip-profile-%C','lumi','python3 -'],input=REMOTE,
                         text=True,capture_output=True,timeout=55,check=True)
        d=json.loads(p.stdout.strip().splitlines()[-1])
        (OUT/'progress.json').write_text(json.dumps(d,indent=2)+'\n')
        print(json.dumps(d),flush=True)
        if d['state']in ['FAILED','PROFILE_FAIL','COMPLETE']:break
    except Exception as exc:print(str(exc),flush=True)
    time.sleep(30)
