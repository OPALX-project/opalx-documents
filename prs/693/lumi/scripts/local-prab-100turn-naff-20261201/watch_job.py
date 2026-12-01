from pathlib import Path
import subprocess,json,time
L=Path(__file__).resolve().parent;J=json.loads((L/'jobs.json').read_text());W=J['workspace'];job=J['analysis_job']
code="""from pathlib import Path
import json,subprocess
W=Path(WORK);out={};p=W/'state.json'
if p.exists():out['analysis']=json.loads(p.read_text())
p=W/'logs/naff100-JOB.log'
if p.exists():out['log_tail']=p.read_text(errors='replace').splitlines()[-5:]
out['queue']=subprocess.check_output(['squeue','-h','-j','JOB','-o','%i %T %M %R'],universal_newlines=True).strip()
print('STATE='+json.dumps(out),flush=True)
""".replace('WORK',repr(W)).replace('JOB',job)
for i in range(150):
 x=subprocess.run(['ssh','-o','ControlPath=none','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=2','-o','BatchMode=yes','-o','ConnectTimeout=10','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=90)
 (L/'watch-latest.log').write_text(x.stdout+'\nSTDERR\n'+x.stderr);x.check_returncode();q=json.loads(next(line[6:]for line in x.stdout.splitlines()if line.startswith('STATE=')));(L/'current-state.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
 if q.get('analysis',{}).get('status')in ['PASS','FAIL'] or not q['queue']:break
 time.sleep(20)
