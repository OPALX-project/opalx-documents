from pathlib import Path
import json,subprocess
L=Path(__file__).resolve().parent;files={n:(L/n).read_text()for n in ['telemetry_v2.py','memory_runner.py']}
remote='''from pathlib import Path
import json,subprocess,hashlib
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130')
if(R/'memory-jobs.json').exists():print('JOBS='+ (R/'memory-jobs.json').read_text());raise SystemExit(0)
for n,s in PAYLOAD.items():(R/n).write_text(s)
s=(R/'profile.sbatch').read_text().replace('prab-gpu-hardware','prab-gpu-memory').replace('00:08:00','00:03:00').replace('logs/profile-%j.log','logs/memory-%j.log').replace('workflow.sha256','memory-workflow.sha256').replace('python3 profile_runner.py','python3 memory_runner.py')
(R/'memory.sbatch').write_text(s)
(R/'memory-workflow.sha256').write_text(''.join('%s  %s\\n'%(hashlib.sha256((R/n).read_bytes()).hexdigest(),n)for n in list(PAYLOAD)+['request.json']))
j=subprocess.check_output(['sbatch','--parsable',str(R/'memory.sbatch')],universal_newlines=True).strip().split(';')[0];assert j.isdigit()
a=dict(root=str(R),job=j,purpose='Correct Python3.6 memory sampler; same 512-step clean case; no extra trace rerun')
(R/'memory-jobs.json').write_text(json.dumps(a,indent=2)+'\\n');print('JOBS='+json.dumps(a),flush=True)
'''.replace('PAYLOAD',repr(files))
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=remote,text=True,capture_output=True,timeout=90)
(L/'memory-submission.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-1100:]);print(p.stderr[-200:]);p.check_returncode()
(L/'memory-jobs.json').write_text(json.dumps(json.loads(next(x[5:]for x in p.stdout.splitlines()if x.startswith('JOBS='))),indent=2)+'\n')
