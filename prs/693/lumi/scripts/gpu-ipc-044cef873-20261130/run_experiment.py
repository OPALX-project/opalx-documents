"""Same-allocation original/shared visibility and IPC controls, no solver changes."""
from pathlib import Path
import os,json,time,subprocess,signal,hashlib,shutil
R=Path(__file__).resolve().parent;J=os.environ['SLURM_JOB_ID'];q=json.loads((R/'request.json').read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(R/'bin/opalx')==q['binary_sha256']
for n,h in q['inputs'].items():assert sha(R/n)==h,n
state=dict(status='RUNNING',job=J,preflights=[],runs=[],steps=4096,ranks=2,macroparticles=131072);statepath=R/'experiment-state.json'
def save():statepath.write_text(json.dumps(state,indent=2)+'\n')
def execute(args,folder,env,limit):
 start=time.monotonic()
 with(folder/'launch.log').open('w')as f:
  p=subprocess.Popen(args,cwd=folder,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=p.wait(timeout=limit)
  except subprocess.TimeoutExpired:
   os.killpg(p.pid,signal.SIGTERM)
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
   code=-1
 result=dict(command=args,folder=str(folder),exit_code=code,wall_s=time.monotonic()-start,status='PASS'if code==0 else'FAIL');return result
common=['srun','--ntasks=2','--kill-on-bad-exit=1','--gres-flags=allow-task-sharing','--cpu-bind=cores']
variants=[('original-ipc0','original',0),('shared-ipc0','shared',0),('shared-ipc1','shared',1)]
baseenv=os.environ.copy();baseenv.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MPICH_GPU_SUPPORT_ENABLED='1',OPALX_PROFILE_EXTERNAL_FIELDS='0',OPALX_PROFILE_TRACKING='0')
for k in ['KOKKOS_TOOLS_LIBS','KOKKOS_PROFILE_LIBRARY','OPALX_TEST_PASSIVE_RING_PROBES']:baseenv.pop(k,None)
save();start=time.monotonic()
try:
 # Do not run tracking with IPC until explicit peer access and GPU-buffer MPI pass.
 for name,mode,ipc in variants:
  F=R/('preflight/'+name+'-'+J);F.mkdir(parents=True);env=baseenv.copy();env['MPICH_GPU_IPC_ENABLED']=str(ipc);env['MPICH_ENV_DISPLAY']='1'
  flags=['--gpus-per-task=1','--gpu-bind=map_gpu:0,1']if mode=='original'else['--gpus-per-node=2','--gpu-bind=none']
  args=common+flags+['python3',str(R/'select_rank.py'),mode,str(F),str(R/'bin/device_probe'),mode,str(F)]
  row=execute(args,F,env,40);row.update(name=name);state['preflights'].append(row);save()
  if row['exit_code']:raise RuntimeError('Preflight failed: '+name)
  ranks=[json.loads((F/('rank-%d.json'%i)).read_text())for i in [0,1]];assert all(r['status']=='PASS'for r in ranks);assert ranks[0]['selected_PCI']!=ranks[1]['selected_PCI'];assert ranks[0]['selected_PCI']==ranks[1]['peer_PCI']
  if mode=='shared':assert all(r['visible_device_count']==2 and r['selected_device']==r['rank']for r in ranks)
  if ipc:assert all(r['direct_hip_IPC_checked']for r in ranks)
  row['devices']=ranks;save();print('PREFLIGHT='+json.dumps(row),flush=True)
 for name,mode,ipc in variants:
  F=R/('emittance-50/outputs/'+name+'-'+J);F.mkdir();shutil.copyfile(R/'emittance-50/short.in',F/'benchmark.in');shutil.copyfile(R/'emittance-50/short.json',F/'case.json');(F/'reference-path.dat').symlink_to('../../reference-path.dat')
  env=baseenv.copy();env['MPICH_GPU_IPC_ENABLED']=str(ipc);env.pop('MPICH_ENV_DISPLAY',None);env['KOKKOS_PRINT_CONFIGURATION']='true'
  flags=['--gpus-per-task=1','--gpu-bind=map_gpu:0,1']if mode=='original'else['--gpus-per-node=2','--gpu-bind=none']
  args=common+flags+['--output='+str(F/'run-rank-%t.log'),'--error='+str(F/'run-rank-%t.stderr'),'python3',str(R/'select_rank.py'),mode,str(F),str(R/'bin/opalx'),'--info','1','--2D5BatchSize','128','benchmark.in']
  row=execute(args,F,env,180);row.update(name=name,mode=mode,ipc=ipc);state['runs'].append(row);save()
  if row['exit_code']:raise RuntimeError('Tracking failed: '+name)
  shutil.copyfile(F/'run-rank-0.log',F/'run.log');(F/'COMPLETED').write_text('Application exit 0\n');print('RUN='+json.dumps(row),flush=True)
 state['status']='PASS'
except Exception as e:state.update(status='FAIL',error=repr(e));raise
finally:state['workload_wall_s']=time.monotonic()-start;save()
