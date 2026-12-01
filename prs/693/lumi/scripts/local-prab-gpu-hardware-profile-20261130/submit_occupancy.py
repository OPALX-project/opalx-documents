from pathlib import Path
import subprocess,json
L=Path(__file__).resolve().parent
s=(L/'occupancy_runner.py').read_text()
remote='''from pathlib import Path
import json,subprocess,hashlib
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130')
if(R/'occupancy-jobs.json').exists():print('JOBS='+ (R/'occupancy-jobs.json').read_text());raise SystemExit(0)
(R/'occupancy_runner.py').write_text(SOURCE)
s=(R/'memory.sbatch').read_text().replace('prab-gpu-memory','prab-gpu-occupancy').replace('logs/memory-%j.log','logs/occupancy-%j.log').replace('memory-workflow.sha256','occupancy-workflow.sha256').replace('python3 memory_runner.py','python3 occupancy_runner.py')
(R/'occupancy.sbatch').write_text(s)
(R/'occupancy-workflow.sha256').write_text('%s  occupancy_runner.py\\n'%hashlib.sha256((R/'occupancy_runner.py').read_bytes()).hexdigest())
j=subprocess.check_output(['sbatch','--parsable',str(R/'occupancy.sbatch')],universal_newlines=True).strip().split(';')[0];assert j.isdigit();a=dict(root=str(R),job=j,steps=128,purpose='Achieved occupancy plus size-aware HBM read/write metrics')
(R/'occupancy-jobs.json').write_text(json.dumps(a,indent=2)+'\\n');print('JOBS='+json.dumps(a),flush=True)
'''.replace('SOURCE',repr(s))
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=remote,text=True,capture_output=True,timeout=90)
(L/'occupancy-submission.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-1000:]);print(p.stderr[-200:]);p.check_returncode()
(L/'occupancy-jobs.json').write_text(json.dumps(json.loads(next(x[5:]for x in p.stdout.splitlines()if x.startswith('JOBS='))),indent=2)+'\n')
