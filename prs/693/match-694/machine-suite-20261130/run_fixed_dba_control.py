"""Same population/seed DBA fixed-step control; change checkpoint-compatible policy only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,subprocess,os,time,signal,hashlib
HERE=Path(__file__).resolve().parent;ROOT=Path('/Users/adelmann/git/rings/match-test')
EXE='/Users/adelmann/git/opalx-match/build_openmp/src/opalx'
inputs=[x for x in json.loads((HERE/'inputs.json').read_text()) if x['case']=='dba']
jobs=[dict(x,ranks=n,turns=t) for t in (1,2) for x in inputs for n in (1,2)]
def run(job):
 tag=f"dba-{job['mode']}-np{job['ranks']}-turns{job['turns']}";base=HERE/'fixed-dba-same-population'/tag;cwd=base/'dba'
 if base.exists():raise RuntimeError(f'Refuse overwrite {tag}')
 cwd.mkdir(parents=True);(base/'fieldmap').symlink_to(ROOT/'fieldmap',target_is_directory=True)
 f=Path(job['input']);text=f.read_text().replace('TURNS=1;',f"TURNS={job['turns']};").replace('CHECKPOINTFREQ=0,','CHECKPOINTFREQ=1000000000,')
 (cwd/f.name).write_text(text)
 command=['/opt/homebrew/bin/mpiexec','-n',str(job['ranks']),'--oversubscribe','--bind-to','none',EXE,'--input',f.name,'--info','2']
 (base/'launch.json').write_text(json.dumps({'cwd':str(cwd),'command':command,'input_sha256':hashlib.sha256(text.encode()).hexdigest()},indent=2)+'\n')
 t=time.monotonic();timed=False
 with (base/'run.log').open('w') as log:
  child=subprocess.Popen(command,cwd=cwd,env=dict(os.environ,OMP_NUM_THREADS='1',OMP_PROC_BIND='false'),stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=child.wait(timeout=1800)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 log=(base/'run.log').read_text(errors='replace');mode=job['mode']
 result=dict(job,tag=tag,directory=str(cwd),log=str(base/'run.log'),exit_code=code,timed_out=timed,wall_s=time.monotonic()-t,
  cof=(cwd/f'{mode}-cof.json').exists(),match=(cwd/f'{mode}-match.json').exists(),completed_turn=f"completed directed turn {job['turns']}" in log)
 (base/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
results=[]
with ThreadPoolExecutor(max_workers=2) as pool:
 for f in as_completed([pool.submit(run,j) for j in jobs]):
  x=f.result();results.append(x);print(json.dumps({k:x[k] for k in ('tag','exit_code','completed_turn','wall_s')}),flush=True)
  with (HERE/'fixed-dba-same-population-records.ndjson').open('a')as out:out.write(json.dumps(x)+'\n')
(HERE/'fixed-dba-same-population-results.json').write_text(json.dumps(results,indent=2)+'\n')
