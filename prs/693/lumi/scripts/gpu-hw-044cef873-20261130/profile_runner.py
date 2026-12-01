"""Bounded device profiling, without solver source changes or overnight queries."""
from pathlib import Path
import os,sys,json,time,subprocess,signal,re,hashlib,shutil
R=Path(__file__).resolve().parent;JOB=os.environ['SLURM_JOB_ID'];RUN=R/('results-'+JOB);RUN.mkdir()
PROF='/opt/rocm-6.3.4/bin/rocprofv3';EXE=R/'bin/opalx'
request=json.loads((R/'request.json').read_text());assert hashlib.sha256(EXE.read_bytes()).hexdigest()==request['binary_sha256']
for n,h in request['inputs'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
report=dict(status='RUNNING',job=JOB,workload_steps=512,macroparticles=131072,phases=[],budget_s=180,profiling_timers=False)
state=R/'profile-state.json'
def save():state.write_text(json.dumps(report,indent=2)+'\n')
save()
def command(args,cwd,limit,logname):
 with(Path(cwd)/logname).open('w')as f:
  start=time.monotonic();p=subprocess.Popen(args,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=p.wait(timeout=limit);timeout=False
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
   code=-1
 return dict(command=args,exit_code=code,timeout=timeout,wall_s=time.monotonic()-start)
metrics=command([PROF,'--list-metrics'],RUN,30,'available-metrics.log');report['metric_listing']=metrics
text=(RUN/'available-metrics.log').read_text();report['metrics_list_bytes']=len(text);save()
monitor_dir=RUN/'telemetry';monitor_dir.mkdir()
monitor=subprocess.Popen([sys.executable,str(R/'telemetry.py'),str(monitor_dir)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
start=time.monotonic()
try:
 # Every phase has exactly the same 512-step deck and final-state comparison.
 groups=[('clean',[]),('trace',['--runtime-trace','--kokkos-trace','--stats','--output-format','csv'])]
 candidates=[('counter-wave',['SQ_WAVES']),('counter-active',['GRBM_COUNT','GRBM_GUI_ACTIVE']),('counter-memory',['TCC_EA_RDREQ_sum','TCC_EA_WRREQ_sum'])]
 for name,names in candidates:
  if all(re.search(r'\b'+re.escape(n)+r'\b',text)for n in names):
   groups.append((name,['--kokkos-trace','--pmc',*names,'--kernel-include-regex','Enge|ScalingFFAMagnet|spatialCandidates|transformBunchTo|rotateBunchTo','--kernel-iteration-range','5-10','--output-format','csv']))
 for name,flags in groups:
  remaining=180-(time.monotonic()-start)
  if remaining<15:report['phases'].append(dict(name=name,status='SKIPPED_BUDGET'));save();continue
  folder=R/('emittance-50/outputs/'+name+'-'+JOB);folder.mkdir()
  shutil.copyfile(R/'emittance-50/profile.in',folder/'benchmark.in');shutil.copyfile(R/'emittance-50/profile.json',folder/'case.json');(folder/'reference-path.dat').symlink_to('../../reference-path.dat')
  app=[str(EXE),'--info','1','--2D5BatchSize','128','benchmark.in']
  if flags:
   output=folder/'hardware';output.mkdir();args=[PROF,*flags,'--output-directory',str(output),'--',*app]
  else:args=app
  row=command(args,folder,min(remaining,100),name+'.log');row.update(name=name,folder=str(folder),status='PASS'if row['exit_code']==0 else'FAIL')
  row['files']=[dict(path=str(p.relative_to(folder)),bytes=p.stat().st_size)for p in folder.rglob('*')if p.is_file()and p.suffix in ['.csv','.json']]
  report['phases'].append(row);save()
  if name=='clean'and row['status']!='PASS':raise RuntimeError('Clean baseline failed')
 report['workload_wall_s']=time.monotonic()-start
 report['status']='PASS'if all(any(x['name']==n and x['status']=='PASS'for x in report['phases'])for n in ['clean','trace'])else'FAILED_TRACE'
 report['counter_capture_pass']=any(x['name'].startswith('counter-')and x['status']=='PASS'for x in report['phases'])
finally:
 (monitor_dir/'STOP').touch()
 try:monitor.wait(timeout=12)
 except subprocess.TimeoutExpired:os.killpg(monitor.pid,signal.SIGTERM);monitor.wait(timeout=5)
 save()
print(json.dumps(report),flush=True)
