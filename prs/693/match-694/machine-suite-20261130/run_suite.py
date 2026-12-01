"""Run native input-deck experiments outside unit_tests and preserve provenance."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import os,subprocess,json,time,hashlib,signal,re
HERE=Path(__file__).resolve().parent
ROOT=Path('/Users/adelmann/git/rings/match-test')
EXE=Path('/Users/adelmann/git/opalx-match/build_openmp/src/opalx')
inputs=json.loads((HERE/'inputs.json').read_text())
jobs=[dict(item,ranks=n) for item in inputs for n in (1,2)]
provenance={'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=EXE.parents[2],text=True).strip(), 'binary_sha256':hashlib.sha256(EXE.read_bytes()).hexdigest(),'threads_per_rank':1,'ranks':[1,2],'case_timeout_s':900,'fixed_step_policy':'checkpoint-compatible path, CHECKPOINTFREQ=1000000000; no checkpoint due','fieldmaps':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'fieldmap').iterdir() if p.is_file()}}
(HERE/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
def run(job):
 tag=f"{job['case']}-{job['mode']}-np{job['ranks']}"
 base=HERE/'runs'/tag; cwd=base/job['case']
 if base.exists():raise RuntimeError(f'Refusing to overwrite existing run {tag}')
 cwd.mkdir(parents=True)
 (base/'fieldmap').symlink_to(ROOT/'fieldmap',target_is_directory=True)
 source=Path(job['input']);(cwd/source.name).write_bytes(source.read_bytes())
 command=['/opt/homebrew/bin/mpiexec','-n',str(job['ranks']),'--oversubscribe','--bind-to','none',str(EXE),'--input',source.name,'--info','4']
 (base/'launch.json').write_text(json.dumps({'command':command,'cwd':str(cwd),'environment':{'OMP_NUM_THREADS':'1','OMP_PROC_BIND':'false'}},indent=2)+'\n')
 start=time.monotonic();timed_out=False
 with (base/'run.log').open('w') as log:
  child=subprocess.Popen(command,cwd=cwd,env=dict(os.environ,OMP_NUM_THREADS='1',OMP_PROC_BIND='false'),stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  try:code=child.wait(timeout=900)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGTERM)
   try:code=child.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 log=(base/'run.log').read_text(errors='replace').replace('\x00','')
 result=dict(job,tag=tag,directory=str(cwd),log=str(base/'run.log'),exit_code=code,timed_out=timed_out,wall_s=time.monotonic()-start,
             cof=(cwd/f"{job['mode']}-cof.json").exists(),match=(cwd/f"{job['mode']}-match.json").exists(),completed_turn='completed directed turn 1' in log)
 result['diagnostic']='\n'.join(line for line in log.splitlines() if re.search(r'Error>|Exception|Unsupported|unsupported|requires|failed|rejected|overlap|Boris boundary trials',line))[-5000:]
 (base/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 return result
results=[]
with ThreadPoolExecutor(max_workers=2) as pool:
 futures=[pool.submit(run,job) for job in jobs]
 for future in as_completed(futures):
  result=future.result();results.append(result)
  with (HERE/'run-records.ndjson').open('a') as f:f.write(json.dumps(result)+'\n')
  print(json.dumps({k:result[k] for k in ('tag','exit_code','cof','match','completed_turn','wall_s','diagnostic')}),flush=True)
(HERE/'run-results.json').write_text(json.dumps(results,indent=2)+'\n')
print(f'Finished {len(results)} native cases.',flush=True)
