from pathlib import Path
import json,hashlib
b=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis')
r=b/'results/merged-pr693-6292012cbc90-cof-smoke.json'
s=json.loads(r.read_text());assert s['status']=='PASS'
text='''# Merged PR #693 COF and smoke validation — 2026-11-26

Source: 6292012cbc90ae1d8a191d55606e347a710df4a3 (PR head a813732ef4f9 plus local host Enge cache fix).
All six jobs completed successfully on two MPI ranks/two GPUs. Binary SHA-256: 0614627406cbff9e708379cda5267ad73c1490dd3313344315a645812fb8ac68.

| Emittance (pi mm mrad) | COF job | COF seconds | Smoke job | Smoke seconds |
|---|---|---|---|---|
'''
for x in s['runs']:
 text+=f"| {x['emittance']} | {x['cof_job']} | {x['cof_native_wall_s']:.4f} | {x['smok_job']} | {x['smoke_native_wall_s']:.3f} |\n"
text+='''
All COFs: converged, STABLE; max absolute residual 2.48690e-14. No particle tracking in COF inputs. DOP853, 0.05 ns COF step and existing tolerances unchanged.

| Bare tune | Paper | OPALX (all three cases) | OPALX minus paper |
|---|---|---|---|
| Qx | 3.233 | 3.2331550674403444 | +0.0001550674403443 |
| Qy (paper Qz) | 2.813 | 2.813216350386136 | +0.0002163503861357 |

Agreement is at the paper's reported three-decimal precision. COF tunes do not depend on beam emittance. Differences from the previous converged reference are +4.204e-10 and +1.863e-10.

Smoke checks: 32 steps, 131072 unique particles retained, finite statistics/particle coordinates and momenta, finite station probes (4358/4360/4360 hits). Tracking timestep 0.02 ns. Smoke duration is not a turn and does not establish tune shifts or long-term stability.

Timing uses native OPALX mainTimer: COF stdout timer, smoke timing.dat. Slurm elapsed includes startup and teardown.

Reproduce validation on LUMI:

```bash
cd /flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="$PWD:$PWD/python-deps"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
~/.venv-h6/bin/python check_merged_runs.py
```

Run metadata: merged-cof-smoke-request.json. Detailed validation: results/merged-pr693-6292012cbc90-cof-smoke.json. Outputs: ../emittance-XX/outputs/{cof,smok}-JOBID/.
'''
(b/'results/merged-pr693-6292012cbc90-cof-smoke.md').write_text(text)
f=b/'SHA256SUMS';lines=f.read_text().splitlines()
for rel in ['check_merged_runs.py','merged-cof-smoke-request.json','results/merged-pr693-6292012cbc90-cof-smoke.json','results/merged-pr693-6292012cbc90-cof-smoke.md']:
 lines=[line for line in lines if not line.endswith('  '+rel)]
 lines.append(hashlib.sha256((b/rel).read_bytes()).hexdigest()+'  '+rel)
f.write_text('\n'.join(lines)+'\n')
print('Saved report and updated checksums.')
