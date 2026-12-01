"""Repeat the historical KV reference and native full-ring current/NS scan."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import subprocess,json,os,time,re
HERE=Path(__file__).resolve().parent
OUT=HERE/'tune-validation';OUT.mkdir(exist_ok=True)
ROOT=Path('/Users/adelmann/git/rings/match-test')
EXE='/Users/adelmann/git/opalx-match/build_openmp/src/opalx'
SOURCE=HERE.parent/'dba-kv-tune-depression/kv_reference.cpp'
# Recompile the unchanged independent historical reference; no OPALX link.
command=['clang++','-std=c++20','-O2','-Wall','-Wextra','-Wpedantic','-Werror',str(SOURCE),'-o',str(OUT/'kv_reference')]
subprocess.run(command,check=True,stdout=(OUT/'reference-build.log').open('w'),stderr=subprocess.STDOUT)
(OUT/'reference-build-command.json').write_text(json.dumps(command,indent=2)+'\n')
for step,label in ((.005,'reference-5mm'),(.0025,'reference-2p5mm')):
 with (OUT/(label+'.log')).open('w') as log:
  subprocess.run([str(OUT/'kv_reference'),str(step),str(OUT/label)],check=True,stdout=log,stderr=subprocess.STDOUT)
print('Independent reference repeated at 5 and 2.5 mm.',flush=True)
base=(ROOT/'dba/nonzero-current.in').read_text().split('TRACK, LINE=')[0]
jobs=[(i,ns,n) for i in (0,100,1000,5000,10000) for ns in (16,32) for n in (1,2)]
def run(job):
 current,ns,n=job;tag=f'I{current:05d}-ns{ns}-np{n}';d=OUT/'runs'/tag;d.mkdir(parents=True,exist_ok=False)
 text=re.sub(r'CURRENT=1000\b',f'CURRENT={current}',base).replace('NS=16,',f'NS={ns},')
 (d/'scan.in').write_text('// DBA KV tune scan: COF and self-consistent MATCH only; no particle tracking.\n'+text+'QUIT;\n')
 command=['/opt/homebrew/bin/mpiexec','-n',str(n),'--oversubscribe','--bind-to','none',EXE,'--input','scan.in','--info','2']
 (d/'launch.json').write_text(json.dumps(command,indent=2)+'\n');t=time.monotonic()
 with (d/'run.log').open('w') as log:
  result=subprocess.run(command,cwd=d,env=dict(os.environ,OMP_NUM_THREADS='1',OMP_PROC_BIND='false'),stdout=log,stderr=subprocess.STDOUT,timeout=900)
 row={'current_A':current,'ns':ns,'ranks':n,'tag':tag,'exit_code':result.returncode,'wall_s':time.monotonic()-t,'directory':str(d)}
 (d/'result.json').write_text(json.dumps(row,indent=2)+'\n');return row
results=[]
with ThreadPoolExecutor(max_workers=2) as pool:
 for f in as_completed([pool.submit(run,j) for j in jobs]):
  row=f.result();results.append(row);print(json.dumps(row),flush=True)
  with (OUT/'run-records.ndjson').open('a') as f:f.write(json.dumps(row)+'\n')
(OUT/'run-results.json').write_text(json.dumps(results,indent=2)+'\n')
