"""Follow only this experiment in the current task, then reduce and collect."""
from pathlib import Path
import subprocess,json,time,shlex,sys
L=Path(__file__).resolve().parent;j=json.loads((L/'jobs.json').read_text());R=j['root']
ssh=['ssh','-o','ControlMaster=auto','-o','ControlPersist=300','-o','ControlPath=/tmp/opalx-candidates-%C','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi']
check='''from pathlib import Path
import json,subprocess
R=Path(ROOT);q={}
for n in ['build-validation.json','profile-state.json']:
 p=R/n
 if p.exists():
  try:
   x=json.loads(p.read_text());q[n]=dict(status=x['status'],tests=len(x.get('tests',[])),phases=[dict(name=p['name'],status=p['status'],wall_s=p['wall_s'])for p in x.get('phases',[])])
  except ValueError:q[n]=dict(status='UPDATING')
p=R/'logs/compile-BUILD.log'
if p.exists():q['compile_tail']=p.read_text(errors='replace').splitlines()[-2:]
q['queue']=subprocess.check_output(['squeue','-h','-j','IDS','-o','%i %T %M %R'],universal_newlines=True).strip()
print('STATE='+json.dumps(q),flush=True)
'''.replace('ROOT',repr(R)).replace('BUILD',j['build_job']).replace('IDS',j['build_job']+','+j['profile_job'])
start=time.monotonic();last=None
while time.monotonic()-start<2700:
 p=subprocess.run([*ssh,'python3 -'],input=check,text=True,capture_output=True,timeout=90)
 (L/'watch-latest.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);p.check_returncode();state=json.loads(next(x[6:]for x in p.stdout.splitlines()if x.startswith('STATE=')))
 print(json.dumps(state),flush=True);(L/'current-state.json').write_text(json.dumps(state,indent=2)+'\n')
 profile=state.get('profile-state.json',{})
 if profile.get('status')=='PASS':break
 if not state['queue']:raise RuntimeError('Experiment jobs left queue without PASS; inspect own accounting/logs')
 if any('DependencyNeverSatisfied'in x for x in state['queue'].splitlines()):raise RuntimeError('Build dependency failed')
 time.sleep(30)
else:raise TimeoutError('Bounded experiment wait elapsed')
source=(L/'analyse_remote.py').read_text();upload='from pathlib import Path\n(Path('+repr(R)+')/"analyse_remote.py").write_text('+repr(source)+')\n'
p=subprocess.run([*ssh,'python3 -'],input=upload,text=True,capture_output=True,timeout=90);p.check_returncode()
script='module load cray-python/3.11.7\nexport PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps\nexport OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1\npython '+shlex.quote(R+'/analyse_remote.py')+'\n'
p=subprocess.run([*ssh,'bash -l'],input=script,text=True,capture_output=True,timeout=180);(L/'analysis.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-3000:],flush=True);print(p.stderr[-1500:],flush=True);p.check_returncode()
for n in ['collect_results.py','make_report.py']:subprocess.run([sys.executable,str(L/n)],check=True)
print('COMPLETE',flush=True)
