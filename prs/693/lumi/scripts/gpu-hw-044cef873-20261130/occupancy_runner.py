"""One small replay for achieved occupancy and correctly sized HBM transactions."""
from pathlib import Path
import json,os,subprocess,time,signal,shutil
R=Path(__file__).resolve().parent;j=os.environ['SLURM_JOB_ID'];F=R/('emittance-50/outputs/occupancy-'+j);F.mkdir()
s=(R/'emittance-50/profile.in').read_text();assert s.count('MAXSTEPS=512,')==1
(F/'benchmark.in').write_text(s.replace('MAXSTEPS=512,','MAXSTEPS=128,'))
q=json.loads((R/'emittance-50/profile.json').read_text());q['max_steps']=128;q['nominal_turns']=128*q['dt_s']/q['reference_period_s'];(F/'case.json').write_text(json.dumps(q,indent=2)+'\n');(F/'reference-path.dat').symlink_to('../../reference-path.dat')
out=F/'hardware';out.mkdir()
args=['/opt/rocm-6.3.4/bin/rocprofv3','--kokkos-trace','--pmc','OccupancyPercent','FetchSize','WriteSize','--kernel-include-regex','Enge|ScalingFFAMagnet|ParallelTracker::forEachElementInBunchFrame|transformBunchTo|rotateBunchTo','--kernel-iteration-range','5-10','--output-format','csv','--output-directory',str(out),'--',str(R/'bin/opalx'),'--info','1','--2D5BatchSize','128','benchmark.in']
start=time.monotonic()
with(F/'run.log').open('w')as f:
 p=subprocess.Popen(args,cwd=F,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 try:code=p.wait(timeout=60)
 except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGTERM);p.wait(timeout=5);code=-1
state=dict(status='PASS'if code==0 else'FAIL',job=j,folder=str(F),steps=128,command=args,exit_code=code,workload_s=time.monotonic()-start)
(R/'occupancy-state.json').write_text(json.dumps(state,indent=2)+'\n');print(json.dumps(state),flush=True)
