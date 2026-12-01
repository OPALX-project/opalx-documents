"""Run actual OPALX with original tolerances; check rank and numerical refinements."""
from pathlib import Path
import json,os,subprocess,time,shutil
ROOT=Path('/Users/adelmann/git/rings/PSI-Injector2/match-zero-current')
OUT=Path(__file__).resolve().parent
REPO=Path('/Users/adelmann/git/opalx-match')
inventory=json.loads(subprocess.check_output(['ctest','--test-dir',str(REPO/'build_openmp'),'--show-only=json-v1'],text=True))
launch=next(t['command'][:-1] for t in inventory['tests'] if t['name']=='TestMatchCmd')
base=(ROOT/'cof.in').read_text()
rows=[]
for label,ranks,dt,h in [('original',1,4e-11,1e-5),('mpi2',2,4e-11,1e-5),('dt20',1,2e-11,1e-5),('fd2x',1,4e-11,2e-5)]:
 case=ROOT/'match-fixed'/label;case.mkdir(parents=True,exist_ok=True)
 if not (case/'bfield.dat').exists():(case/'bfield.dat').symlink_to(ROOT/'bfield.dat')
 text=base.replace('FILE="lattice.in"','FILE="../../lattice.in"').replace('DT=4e-11',f'DT={dt:.17g}').replace('FDSTEP={1e-5, 1e-6, 1e-5, 1e-6}',f'FDSTEP={{{h:.17g},{h/10:.17g},{h:.17g},{h/10:.17g}}}')
 (case/'cof-match.in').write_text(text)
 prefix=launch.copy();prefix[prefix.index('-n')+1]=str(ranks)
 command=prefix+[str(REPO/'build_openmp/src/opalx'),'--input','cof-match.in','--info','4']
 t=time.monotonic()
 with (OUT/f'after-{label}.log').open('w') as log:
  result=subprocess.run(command,cwd=case,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_PROC_BIND':'false'},stdout=log,stderr=subprocess.STDOUT,timeout=180)
 row=dict(case=label,ranks=ranks,dt=dt,fd=h,exit=result.returncode,seconds=time.monotonic()-t,command=command)
 if (case/'cof.json').exists():
  a=json.loads((case/'cof.json').read_text())['orbits'][0]
  row.update(stability=a['optics']['stability'],moduli=[abs(complex(v['real'],v['imag'])) for v in a['optics']['eigenvalues'][::2]],energy_drift=a['diagnostics']['relative_energy_drift'])
  shutil.copyfile(case/'cof.json',OUT/f'after-{label}-cof.json')
 if (case/'matched.json').exists():
  a=json.loads((case/'matched.json').read_text());row['match']=a['diagnostics']
  shutil.copyfile(case/'matched.json',OUT/f'after-{label}-matched.json')
 rows.append(row);print(json.dumps(row),flush=True)
 (OUT/'after-resolution.json').write_text(json.dumps(rows,indent=2)+'\n')
assert all(r['exit']==0 for r in rows)
assert (OUT/'after-original-cof.json').read_bytes()==(OUT/'after-mpi2-cof.json').read_bytes()
assert (OUT/'after-original-matched.json').read_bytes()==(OUT/'after-mpi2-matched.json').read_bytes()
