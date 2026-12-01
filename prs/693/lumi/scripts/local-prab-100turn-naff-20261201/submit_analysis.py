from pathlib import Path
import hashlib,json,subprocess
L=Path(__file__).resolve().parent
R='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130'
W=R+'/analysis/naff100-20261201'
batch='''#!/bin/bash -l
#SBATCH --job-name=prab-naff100
#SBATCH --account=project_465002453
#SBATCH --partition=small
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --mem=64G
#SBATCH --time=01:30:00
#SBATCH --chdir=__WORKSPACE__
#SBATCH --output=__WORKSPACE__/logs/naff100-%j.log
set -euo pipefail
sha256sum --check workflow.sha256
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="__RUN_ROOT__/postprocess-helpers:$base/naff-dba-deps:$base/naff-python311-deps:__RUN_ROOT__/analysis"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
export MPLCONFIGDIR="/tmp/prab-naff100-$SLURM_JOB_ID" XDG_CACHE_HOME="/tmp/prab-naff100-cache-$SLURM_JOB_ID" NUMBA_CACHE_DIR="/tmp/prab-naff100-numba-$SLURM_JOB_ID"
python analyse_100turn.py
'''.replace('__WORKSPACE__',W).replace('__RUN_ROOT__',R)
(L/'analysis-cpu.sbatch').write_text(batch)
payload={'analyse_100turn.py':(L/'analyse_100turn.py').read_text(),'analysis-cpu.sbatch':batch}
code='''from pathlib import Path
import json,hashlib,subprocess,fcntl
R=Path(ROOT);W=Path(WORK);W.mkdir(parents=True,exist_ok=True);(W/'logs').mkdir(exist_ok=True)
lock=(W/'submit.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
if (W/'jobs.json').exists():print('JOBS='+ (W/'jobs.json').read_text());raise SystemExit(0)
assert not (W/'results').exists(),'Inspect existing partial results before submission'
q=json.loads((R/'baseline-request.json').read_text());ids=[str(x['job'])for x in q['production']]
states=subprocess.check_output(['sacct','-X','-j',','.join(ids),'--noheader','--parsable2','--format=JobIDRaw,State,ExitCode'],universal_newlines=True)
for j in ids:assert any(line.startswith(j+'|COMPLETED|0:0')for line in states.splitlines()),j
for n,s in PAYLOAD.items():(W/n).write_text(s)
probe=subprocess.run(['sbatch','--test-only',str(W/'analysis-cpu.sbatch')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
(W/'cpu-partition-test.log').write_text(probe.stdout+'\\nSTDERR\\n'+probe.stderr)
batch=(W/'analysis-cpu.sbatch').read_text();partition='small'
if probe.returncode:
 assert any(s in probe.stderr for s in ['Invalid account','Invalid partition','invalid partition','AssocMaxSubmitJobLimit']),probe.stderr
 partition='small-g';batch=batch.replace('--partition=small','--partition=small-g').replace('#SBATCH --mem=64G','#SBATCH --gpus-per-node=1\\n#SBATCH --mem=64G')
(W/'analysis.sbatch').write_text(batch)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();names=sorted(list(PAYLOAD)+['analysis.sbatch']);(W/'workflow.sha256').write_text(''.join('%s  %s\\n'%(sha(W/n),n)for n in names))
j=subprocess.check_output(['sbatch','--parsable',str(W/'analysis.sbatch')],universal_newlines=True).strip().split(';')[0];assert j.isdigit()
out=dict(root=str(R),workspace=str(W),analysis_job=j,production=ids,outputs=str(W/'results'),partition=partition,cpu_workers=6,note='CPU-only NAFF analysis; small-g fallback reserves one GPU because project lacks small CPU partition association, but launches no GPU work',workflow_sha256=sha(W/'workflow.sha256'))
(W/'jobs.json').write_text(json.dumps(out,indent=2)+'\\n');print('JOBS='+json.dumps(out),flush=True)
'''.replace('ROOT',repr(R)).replace('WORK',repr(W)).replace('PAYLOAD',repr(payload))
(L/'staging-code.py').write_text(code)
p=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=120)
(L/'submission.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-2500:]);print(p.stderr[-1200:]);p.check_returncode();j=json.loads(next(x[5:]for x in p.stdout.splitlines()if x.startswith('JOBS=')));(L/'jobs.json').write_text(json.dumps(j,indent=2)+'\n')
