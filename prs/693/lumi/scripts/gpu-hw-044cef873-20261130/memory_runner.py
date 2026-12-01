from pathlib import Path
import subprocess,sys,os,json,time,signal,shutil
R=Path(__file__).resolve().parent;j=os.environ['SLURM_JOB_ID'];D=R/('memory-results-'+j);D.mkdir();(D/'PHASE').write_text('idle_before')
p=subprocess.Popen([sys.executable,str(R/'telemetry_v2.py'),str(D)],start_new_session=True)
time.sleep(3)
F=R/('emittance-50/outputs/memory-clean-'+j);F.mkdir()
for old,new in [('profile.in','benchmark.in'),('profile.json','case.json')]:shutil.copyfile(R/'emittance-50'/old,F/new)
(F/'reference-path.dat').symlink_to('../../reference-path.dat');(D/'PHASE').write_text('tracking')
start=time.monotonic()
with(F/'run.log').open('w')as log:
 q=subprocess.Popen([str(R/'bin/opalx'),'--info','1','--2D5BatchSize','128','benchmark.in'],cwd=F,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=q.wait(timeout=45)
 except subprocess.TimeoutExpired:os.killpg(q.pid,signal.SIGTERM);q.wait(timeout=5);code=-1
elapsed=time.monotonic()-start;(D/'PHASE').write_text('idle_after');time.sleep(3);(D/'STOP').touch()
try:p.wait(timeout=12)
except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGTERM);p.wait(timeout=5)
selection=json.loads((D/'device-selection.json').read_text())
state=dict(status='PASS'if code==0 and selection['status']=='PASS'else'FAIL',job=j,exit_code=code,workload_s=elapsed,folder=str(F),telemetry=str(D))
(R/'memory-state.json').write_text(json.dumps(state,indent=2)+'\n');print(json.dumps(state),flush=True)
