"""Actual OPALX COF/MATCH sensitivity study; preserve acceptance tolerances."""
from pathlib import Path
import json,os,subprocess
ROOT=Path('/Users/adelmann/git/rings/PSI-Injector2/match-zero-current')
OUT=Path(__file__).resolve().parent
REPO=Path('/Users/adelmann/git/opalx-match')
inventory=json.loads(subprocess.check_output(['ctest','--test-dir',str(REPO/'build_openmp'),'--show-only=json-v1'],text=True))
prefix=next(t['command'][:-1] for t in inventory['tests'] if t['name']=='TestMatchCmd')
base=(ROOT/'cof.in').read_text()
rows=[]
for label,dt,h,method in [('rk4',4e-11,1e-5,'RK4'),('dt10',1e-11,1e-5,'DOP853'),('dt2p5',2.5e-12,1e-5,'DOP853'),('fd100',4e-11,1e-4,'DOP853'),('fd1000',4e-11,1e-3,'DOP853')]:
 case=ROOT/'match-fix-study'/label;case.mkdir(parents=True,exist_ok=True)
 if not (case/'bfield.dat').exists():(case/'bfield.dat').symlink_to(ROOT/'bfield.dat')
 text=base.replace('FILE="lattice.in"','FILE="../../lattice.in"').replace('DT=4e-11',f'DT={dt:.17g}').replace('TIMEINTEGRATOR="DOP853"',f'TIMEINTEGRATOR="{method}"').replace('MAXSTEPS=20000','MAXSTEPS=100000').replace('FDSTEP={1e-5, 1e-6, 1e-5, 1e-6}',f'FDSTEP={{{h:.17g}, {h/10:.17g}, {h:.17g}, {h/10:.17g}}}')
 (case/'cof-match.in').write_text(text)
 command=prefix+[str(REPO/'build_openmp/src/opalx'),'--input','cof-match.in','--info','4']
 with (OUT/f'before-{label}.log').open('w') as log:
  result=subprocess.run(command,cwd=case,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_PROC_BIND':'false'},stdout=log,stderr=subprocess.STDOUT,timeout=60)
 row=dict(case=label,dt=dt,fd=h,method=method,exit=result.returncode)
 if (case/'cof.json').exists():
  a=json.loads((case/'cof.json').read_text())['orbits'][0]
  row.update(stability=a['optics']['stability'],moduli=[abs(complex(v['real'],v['imag'])) for v in a['optics']['eigenvalues'][::2]],energy_drift=a['diagnostics']['relative_energy_drift'])
 rows.append(row);print(json.dumps(row),flush=True)
 (OUT/'before-resolution.json').write_text(json.dumps(rows,indent=2)+'\n')
