"""Input-only FD, NS and reference-step checks of the accepted finite-current maps."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,subprocess,os,re,time,numpy as np
HERE=Path(__file__).resolve().parent;ROOT=Path('/Users/adelmann/git/rings/match-test');EXE='/Users/adelmann/git/opalx-match/build_openmp/src/opalx'
jobs=[(case,variant) for case in ('dba','injector2-2mev','injector2-5mev') for variant in ('fd-half','ns-double','cof-dt-half')]
def run(job):
 case,variant=job;base=HERE/'map-convergence'/f'{case}-{variant}';cwd=base/case;cwd.mkdir(parents=True,exist_ok=False);(base/'fieldmap').symlink_to(ROOT/'fieldmap',target_is_directory=True)
 text=(ROOT/case/'nonzero-current.in').read_text();text=text[:text.index('TRACK, LINE=')]
 if variant=='fd-half':text=text.replace('FDSTEP={1e-5,1e-5,1e-5,1e-5,1e-5,1e-5}','FDSTEP={5e-6,5e-6,5e-6,5e-6,5e-6,5e-6}')
 elif variant=='ns-double':text=text.replace('NS=16,','NS=32,')
 else:
  text=re.sub(r'REAL COF_DT=([^;]+);',lambda m:'REAL COF_DT='+format(float(m[1])/2,'.17g')+';',text)
 (cwd/'check.in').write_text(text+'QUIT;\n');t=time.monotonic()
 with(base/'run.log').open('w')as f:
  child=subprocess.run(['/opt/homebrew/bin/mpiexec','-n','1','--oversubscribe','--bind-to','none',EXE,'--input','check.in','--info','2'],cwd=cwd,env=dict(os.environ,OMP_NUM_THREADS='1',OMP_PROC_BIND='false'),stdout=f,stderr=subprocess.STDOUT)
 result={'case':case,'variant':variant,'exit_code':child.returncode,'wall_s':time.monotonic()-t,'directory':str(cwd)}
 (base/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
results=[]
with ThreadPoolExecutor(max_workers=2)as pool:
 for f in as_completed([pool.submit(run,j) for j in jobs]):
  x=f.result();results.append(x);print(json.dumps(x),flush=True)
(HERE/'map-convergence-results.json').write_text(json.dumps(results,indent=2)+'\n')
