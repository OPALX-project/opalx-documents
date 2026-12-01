"""Halve only particle TRACK_DT for complete Injector first-return samples."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,subprocess,os,time,signal
HERE=Path(__file__).resolve().parent; ROOT=Path('/Users/adelmann/git/rings/match-test')
EXE='/Users/adelmann/git/opalx-match/build_openmp/src/opalx'
jobs=[j for j in json.loads((HERE/'run-results.json').read_text()) if j['case'] in ('injector2-2mev','injector2-5mev') and j['ranks']==1 and j['completed_turn'] and j['exit_code']==0]
def run(j):
 base=HERE/'tracking-dt-half'/j['tag'];cwd=base/j['case']
 if base.exists():raise RuntimeError(f'Refuse overwrite {base}')
 cwd.mkdir(parents=True);(base/'fieldmap').symlink_to(ROOT/'fieldmap',target_is_directory=True)
 f=Path(j['input']);s=f.read_text().replace('TURNS=1;','TURNS=2;').replace('REAL TRACK_DT=1e-11;','REAL TRACK_DT=5e-12;');assert 'REAL TRACK_DT=5e-12;' in s
 (cwd/f.name).write_text(s)
 command=['/opt/homebrew/bin/mpiexec','-n',str(j['ranks']),'--oversubscribe','--bind-to','none',EXE,'--input',f.name,'--info','2']
 (base/'launch.json').write_text(json.dumps({'command':command,'cwd':str(cwd),'purpose':'first complete particle-return covariance; extra reference turn only to collect the late arrivals'},indent=2)+'\n')
 t=time.monotonic();timeout=False
 with (base/'run.log').open('w') as log:
  child=subprocess.Popen(command,cwd=cwd,env=dict(os.environ,OMP_NUM_THREADS='1',OMP_PROC_BIND='false'),stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=child.wait(timeout=900)
  except subprocess.TimeoutExpired:
   timeout=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 result={'tag':j['tag'],'case':j['case'],'mode':j['mode'],'ranks':j['ranks'],'exit_code':code,'timeout':timeout,'wall_s':time.monotonic()-t,'directory':str(cwd)}
 (base/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
out=[]
with ThreadPoolExecutor(max_workers=2) as pool:
 for f in as_completed([pool.submit(run,j) for j in jobs]):
  result=f.result();out.append(result);print(json.dumps(result),flush=True)
  with (HERE/'tracking-dt-half-records.ndjson').open('a') as w:w.write(json.dumps(result)+'\n')
(HERE/'tracking-dt-half-results.json').write_text(json.dumps(out,indent=2)+'\n')
