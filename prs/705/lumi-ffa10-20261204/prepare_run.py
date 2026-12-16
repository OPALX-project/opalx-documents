#!/usr/bin/env python3
"""Stage only immutable historical inputs; no simulation or fitting."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parent
S=Path('/flash/project_465002453/2d5-PRAB-PAPER/emittance-90/outputs/prod-24065130/input-snapshot')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest={}
for line in (S/'SHA256SUMS').read_text().splitlines():
 h,n=line.split(maxsplit=1)
 n=n.lstrip('*')
 if n.startswith('./'):n=n[2:]
 manifest[n]=h
(R/'input-snapshot').mkdir(exist_ok=True)
for name,h in manifest.items():
 assert sha(S/name)==h,name
 shutil.copy2(S/name,R/'input-snapshot'/name)
shutil.copy2(S/'SHA256SUMS',R/'input-snapshot/SHA256SUMS')
text=(S/'benchmark.in').read_text()
assert 'PIPEMODE="NONE"' in text and 'MAXSTEPS=182825' in text
case=json.loads((S/'case.json').read_text())
assert case['macroparticles']==131072 and case['dt_s']==2e-11 and case['max_steps']==182825
for name in ['lattice.in','emittance-90-particles.dat']:shutil.copy2(S/name,R/name)
for name in ['benchmark.in','case.json','reference-path.dat']:shutil.copy2(S/name,R/'run'/name)
(R/'input-provenance.json').write_text(json.dumps(dict(source=str(S),source_hashes=manifest,
 scope='Exact historical 90pi RF/NONE baseline. No physics/input changes; production oneMPIrank, oneMI250 GCD.',
 original_production_job=24065130,original_analysis_job=24092607),indent=2)+'\n')
print('STAGED_FROZEN_90_RF_NONE',flush=True)
