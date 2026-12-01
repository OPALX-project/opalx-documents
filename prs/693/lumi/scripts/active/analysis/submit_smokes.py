from pathlib import Path
import json,hashlib,subprocess,datetime
B=Path('/flash/project_465002453/2d5-PRAB-PAPER');a=B/'analysis';p=a/'rf-smoke-request-20261127.json';assert not p.exists(),str(p)
source={}
for e in [50,70,90]:
 d=B/f'emittance-{e}';subprocess.check_call(['sha256sum','--check','SHA256SUMS'],cwd=str(d),stdout=subprocess.DEVNULL)
 for name in [f'emittance-{e}-particles.dat',f'emittance-{e}/reference-path.dat',f'analysis/emittance-{e}-source-labels.npz']+[f'emittance-{e}/emittance-{e}-{m}.{ext}' for m in ['smok','prod'] for ext in ['in','json']]:source[name]=hashlib.sha256((B/name).read_bytes()).hexdigest()
source['lattice.in']=hashlib.sha256((B/'lattice.in').read_bytes()).hexdigest()
r=dict(created_UTC=datetime.datetime.utcnow().isoformat()+'Z',source_head='f8ac635389152f906f0df022978e6a834e671ba0',executable='/flash/project_465002453/opalx-pr693/bin/opalx-production-f8ac63538915',binary_sha256='cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c',inputs=source,smokes=[],production=[],production_gate='ALL3smokes must pass physics diagnostics before submission')
p.write_text(json.dumps(r,indent=2)+'\n')
for e in [50,70,90]:
 d=B/f'emittance-{e}';job=subprocess.check_output(['sbatch','--parsable','--chdir='+str(d),'--output='+str(d/'logs/%j.log'),str(a/'run_rf.sbatch'),str(e),'smok'],universal_newlines=True).strip().split(';')[0]
 r['smokes'].append(dict(emittance=e,job=job));p.write_text(json.dumps(r,indent=2)+'\n');print(e,job,flush=True)
