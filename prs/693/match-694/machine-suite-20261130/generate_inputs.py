"""Create two self-contained entry decks per machine; preserve historical inputs."""
from pathlib import Path
import re,json,math,hashlib
ROOT=Path('/Users/adelmann/git/rings/match-test')
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'all-ring-validation-20261129/runs'
CASES=[('dba',1000.),('ffa-6cell',.001),('psi-ring-80',.002),('psi-ring-100',.002),('injector2-2mev',.002),('injector2-5mev',.002),('injector2-870kev',.002),('injector2-868p5kev',.002)]
manifest=[]
for case,current in CASES:
 d=ROOT/case
 setup=(d/('orbit.in' if (d/'orbit.in').exists() else 'setup.in')).read_text()
 setup=re.sub(r'^\s*MATCHED:\s*MATCH,[\s\S]*?;', '',setup,flags=re.M)
 lattice=(ROOT/'psi-ring-lattice.in' if case.startswith('psi-ring') else ROOT/'dba-kv/lattice.in' if case=='dba' else d/'lattice.in').read_text()
 old=json.loads((OLD/f'{case}-np1-cof'/case/'cof.json').read_text())['orbits'][0]
 launch=old['solution']['launch']; pos=launch['position_m']; p=launch['momentum_mc']
 theta=math.atan2(p[0],p[2]); u=math.hypot(*p)
 matrix=old['optics']['one_turn_matrix']
 phases=[math.acos(max(-1.,min(1.,(matrix[k][k]+matrix[k+1][k+1])/2)))/(2*math.pi) for k in (0,2)]
 eps=[2e-6,7e-6] if phases[0]<=phases[1] else [7e-6,2e-6]
 for mode in ('zero-current','nonzero-current'):
  finite=mode=='nonzero-current'; I=current if finite else 0.
  body=setup
  # Preserve verified COF controls; use the same orbit in a tangent section.
  body=re.sub(r'X=[-+\d.eE]+, PX=[-+\d.eE]+, Y=0, PY=0,','X=0, PX=0, Y=0, PY=0,',body)
  section='SECTION={'+','.join(f'{v:.17g}' for v in [pos[0],0.,pos[2],theta,0.,0.])+'},'
  body,n=re.subn(r'SECTION=\{[^}]*\},',section,body)
  if n==0:
   body=body.replace('    X=0, PX=0, Y=0, PY=0,','    '+section+'\n    X=0, PX=0, Y=0, PY=0,')
  assert 'SECTION={' in body,case
  body=re.sub(r'REAL N_PARTICLES=\d+;', f'REAL N_PARTICLES={256 if case=="dba" else 4096};',body)
  body=re.sub(r'ENABLEHDF5=FALSE','ENABLEHDF5=TRUE',body)
  body=re.sub(r'PSDUMPFREQ=0','PSDUMPFREQ=1000000000',body)
  body=re.sub(r'STATDUMPFREQ=0','STATDUMPFREQ=1000000000',body)
  body=body.replace('REPARTFREQ=0,',f'REPARTFREQ=0, CHECKPOINTFREQ={0 if case=="dba" else 1000000000},')
  body=re.sub(r'STEPINFOFQ=\d+','STEPINFOFQ=1000000000',body)
  body=re.sub(r'SIGMAZ=[^,;]+, SIGMAPZ=[^;]+;',f'SIGMAZ=1e-9, SIGMAPZ={u*1e-8:.17g};',body)
  if finite:body=body.replace('TYPE=MULTIVARIATEGAUSS','TYPE=KV')
  body=re.sub(r'FS: FIELDSOLVER,[^;]*;',f'FS: FIELDSOLVER, TYPE={"KV, CURRENT="+format(I,".17g") if finite else "NONE, NX=16, NY=16, NZ=16"};',body)
  if case=='dba':body=body.replace('REAL TRACK_DT=2.5e-11;', 'REAL TRACK_DT=1.25e-11;')
  body=body.replace('OUTPUT="cof.json"',f'OUTPUT="{mode}-cof.json"')
  # Probe uses legacy YSTART/YEND for laboratory Z, with endpoints in millimetres.
  ex=[math.cos(theta),-math.sin(theta)]; width=.1
  a=[1000*(pos[0]-width*ex[0]),1000*(pos[2]-width*ex[1])]
  b=[1000*(pos[0]+width*ex[0]),1000*(pos[2]+width*ex[1])]
  probe=f'SECTION_PICKUP: PROBE, XSTART={a[0]:.17g}, YSTART={a[1]:.17g},\n    XEND={b[0]:.17g}, YEND={b[1]:.17g}, OUTFN="{mode}-section";\n'
  lat=lattice
  ring=re.search(r'(?m)^(\w+):\s*RING\s*=\s*\(([^)]*)\)',lat)
  assert ring,case
  line=ring.group(1)
  lat=lat[:ring.start()]+probe+lat[ring.start():]
  lat=re.sub(r'(?m)^('+line+r':\s*RING\s*=\s*\()([^)]*)(\))',r'\1\2, SECTION_PICKUP\3',lat,count=1)
  body=re.sub(r'CALL, FILE="[^"]*lattice.in";',lambda _:lat,body,count=1)
  assert 'CALL,' not in body,case
  # Replace inherited commentary to avoid stale zero-current/unrelated-section claims.
  body='\n'.join(s for s in body.splitlines() if not s.lstrip().startswith('//'))
  if finite:
   match=f'MATCHED: MATCH, ORBIT=ORBIT, SPACECHARGE=KV, CURRENT={I:.17g},\n    EMITTANCES_N={{2e-6,7e-6}}, NS=16, RICHARDSON=1, FDSTEP={{1e-5,1e-5,1e-5,1e-5,1e-5,1e-5}}, OUTPUT="{mode}-match.json";'
  else:
   match=f'MATCHED: MATCH, ORBIT=ORBIT, MODEEMITTANCES_N={{{eps[0]:.17g},{eps[1]:.17g}}},\n    OUTPUT="{mode}-match.json";'
  head=f'''// {case}: {mode}; self-contained COF, MATCH and one directed turn.
// Fixed physical fields; COF is recomputed from a reference-aligned orbit seed.
// N={256 if case=="dba" else 4096}, imposed axial momentum width sigma_uz/u0=1e-8, prescribed coasting current {I:.17g} A.
// Tracking policy: {"default all-particle boundary refinement" if case=="dba" else "checkpoint-compatible fixed steps; no checkpoint due"}.
// N=256 DBA is a small-population demonstration, not a scalability benchmark.
// No acceptance tolerances relaxed; inherited COF controls retained. Unsupported/unstable cases must reject explicitly.
// Maps, where used, remain in ../fieldmap. Run from this directory.
// Example: OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe \\
//   --bind-to none /path/to/opalx --input {mode}.in --info 2
'''
  text=head+('// FFA reconstruction: k=1.16 reuses a harmonic shape fitted at k=0.7.\n// Support bounds are not chamber acceptance; the orbit extends beyond the old\n// 0.55 m chamber radius. Finite-current field overlaps remain unsupported.\n' if case=='ffa-6cell' else '')+body.strip()+'\n\n'+match+f'\n\nTRACK, LINE={line}, BEAM=BEAM1, DT=TRACK_DT, MAXSTEPS=100000;\n    RUN, METHOD="PARALLEL", FIELDSOLVER=FS, TURNS=1;\nENDTRACK;\nQUIT;\n'
  out=d/(mode+'.in');out.write_text(text)
  manifest.append({'case':case,'mode':mode,'current_A':I,'input':str(out),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'section':[*pos,theta], 'old_positive_phases':phases,'particles':256 if case=='dba' else 4096})
(HERE/'inputs.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Created',len(manifest),'entry decks, retaining historical files.')
