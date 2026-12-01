from pathlib import Path
import subprocess,json
L=Path(__file__).resolve().parent
files={n:(L/n).read_text()for n in ['profile_runner.py','telemetry.py']}
remote='''from pathlib import Path
import json,hashlib,shutil,subprocess,fcntl
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130');B=R.parent/'full10-044cef873-20261130'
R.mkdir(exist_ok=True);lock=(R/'submission.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
if (R/'jobs.json').exists():print('JOBS='+ (R/'jobs.json').read_text());raise SystemExit(0)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
parent=json.loads((B/'baseline-request.json').read_text());assert sha(parent['executable'])==parent['binary_sha256']
for d in ['bin','logs','emittance-50','emittance-50/outputs']:(R/d).mkdir(exist_ok=True)
inputs={}
for n in ['lattice.in','emittance-50-particles.dat','emittance-50/reference-path.dat']:
 assert sha(B/n)==parent['inputs'][n];shutil.copyfile(B/n,R/n);inputs[n]=sha(R/n)
shutil.copy2(B/'bin/opalx',R/'bin/opalx')
s=(B/'emittance-50/emittance-50-prod.in').read_text();assert s.count('MAXSTEPS=182825,')==1
(R/'emittance-50/profile.in').write_text(s.replace('MAXSTEPS=182825,','MAXSTEPS=512,'))
case=json.loads((B/'emittance-50/emittance-50-prod.json').read_text());case['max_steps']=512;case['nominal_turns']=512*case['dt_s']/case['reference_period_s'];(R/'emittance-50/profile.json').write_text(json.dumps(case,indent=2)+'\\n')
for n in ['emittance-50/profile.in','emittance-50/profile.json']:inputs[n]=sha(R/n)
for n in ['lattice.in','emittance-50-particles.dat']:(R/'emittance-50/outputs'/n).symlink_to('../../'+n)
for n,s in PAYLOAD.items():(R/n).write_text(s)
(R/'request.json').write_text(json.dumps(dict(binary_sha256=parent['binary_sha256'],source_fingerprint=parent['source_fingerprint'],checkpoint_commit=parent['checkpoint_commit'],inputs=inputs,clean_steps=512,workload_budget_s=180),indent=2)+'\\n')
(R/'workflow.sha256').write_text(''.join('%s  %s\\n'%(sha(R/n),n)for n in ['profile_runner.py','telemetry.py','request.json']))
script='''+repr('''#!/bin/bash -l
#SBATCH --job-name=prab-gpu-hardware
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:08:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130/logs/profile-%j.log
set -euo pipefail
sha256sum --check workflow.sha256
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
unset OPALX_TEST_PASSIVE_RING_PROBES KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY
module list > logs/modules-${SLURM_JOB_ID}.txt 2>&1
scontrol show job "$SLURM_JOB_ID" > logs/job-${SLURM_JOB_ID}.txt
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --gres-flags=allow-task-sharing --cpu-bind=cores python3 profile_runner.py
''')+'''
(R/'profile.sbatch').write_text(script)
job=subprocess.check_output(['sbatch','--parsable',str(R/'profile.sbatch')],universal_newlines=True).strip().split(';')[0];assert job.isdigit()
state=dict(root=str(R),job=job,binary_sha256=parent['binary_sha256'],workload_budget_s=180,overnight_jobs_queried=False)
(R/'jobs.json').write_text(json.dumps(state,indent=2)+'\\n');print('JOBS='+json.dumps(state),flush=True)
'''
remote=remote.replace('PAYLOAD',repr(files))
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=remote,text=True,capture_output=True,timeout=120)
(L/'submission.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-1800:]);print(p.stderr[-500:]);p.check_returncode()
q=json.loads(next(x[5:]for x in p.stdout.splitlines()if x.startswith('JOBS=')));(L/'jobs.json').write_text(json.dumps(q,indent=2)+'\n')
