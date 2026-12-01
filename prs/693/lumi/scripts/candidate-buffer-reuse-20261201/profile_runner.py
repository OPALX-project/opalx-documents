"""Same-GPU ABBA timing and matched counter captures for one storage change."""
from pathlib import Path
import os,json,time,subprocess,signal,hashlib,shutil
R=Path(__file__).resolve().parent;job=os.environ['SLURM_JOB_ID'];q=json.loads((R/'request.json').read_text())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for n,h in q['inputs'].items():assert sha(R/n)==h,n
for n in ['baseline','candidate']:assert sha(R/'bin'/n)==q['binaries'][n],n
assert json.loads((R/'build-validation.json').read_text())['status']=='PASS'
report=dict(status='RUNNING',job=job,phases=[],steps=512,counter_steps=128,macroparticles=131072,profiling_timers=False)
state=R/'profile-state.json';save=lambda:state.write_text(json.dumps(report,indent=2)+'\n')
save();start=time.monotonic()
base=['--info','1','--2D5BatchSize','128','benchmark.in'];prof='/opt/rocm-6.3.4/bin/rocprofv3'
sequence=[('clean-baseline-1','baseline',512,[]),('clean-candidate-1','candidate',512,[]),('clean-candidate-2','candidate',512,[]),('clean-baseline-2','baseline',512,[]),('trace-candidate','candidate',512,['--runtime-trace','--kokkos-trace','--stats','--output-format','csv'])]
flags=['--kokkos-trace','--pmc','OccupancyPercent','FetchSize','WriteSize','--kernel-include-regex','CandidateSelection|Enge|ScalingFFAMagnet|ParallelTracker::forEachElementInBunchFrame|transformBunchTo|rotateBunchTo','--kernel-iteration-range','5-10','--output-format','csv']
sequence.insert(4, ('trace-baseline','baseline',512,['--runtime-trace','--kokkos-trace','--stats','--output-format','csv']))
sequence += [('counter-baseline','baseline',128,flags),('counter-candidate','candidate',128,flags)]
try:
 for name,which,steps,flags in sequence:
  F=R/('emittance-50/outputs/'+name+'-'+job);F.mkdir()
  s=(R/'emittance-50/profile.in').read_text();assert s.count('MAXSTEPS=512,')==1
  (F/'benchmark.in').write_text(s if steps==512 else s.replace('MAXSTEPS=512,','MAXSTEPS=128,'))
  case=json.loads((R/'emittance-50/profile.json').read_text());case['max_steps']=steps;case['nominal_turns']=steps*case['dt_s']/case['reference_period_s'];(F/'case.json').write_text(json.dumps(case,indent=2)+'\n');(F/'reference-path.dat').symlink_to('../../reference-path.dat')
  app=[str(R/'bin'/which),*base]
  if flags:
   hardware=F/'hardware';hardware.mkdir();command=[prof,*flags,'--output-directory',str(hardware),'--',*app]
  else:command=app
  phase_start=time.monotonic()
  with(F/'run.log').open('w')as f:
   p=subprocess.Popen(command,cwd=F,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
   try:code=p.wait(timeout=75)
   except subprocess.TimeoutExpired:
    os.killpg(p.pid,signal.SIGTERM)
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
    code=-1
  row=dict(name=name,which=which,steps=steps,folder=str(F),command=command,wall_s=time.monotonic()-phase_start,exit_code=code,status='PASS'if code==0 else'FAIL');report['phases'].append(row);save();print(json.dumps(row),flush=True)
  if code:raise RuntimeError('Capture failed: '+name)
  if time.monotonic()-start>270:raise RuntimeError('Profile workload budget exceeded')
 report['status']='PASS'
finally:
 report['workload_wall_s']=time.monotonic()-start;save()
