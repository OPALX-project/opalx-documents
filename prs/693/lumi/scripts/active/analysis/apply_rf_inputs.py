#!/usr/bin/env python3
"""Install checksum-guarded RF inputs only. Never execute OPALX or submit jobs."""
from pathlib import Path
import hashlib,json,os,stat,tarfile,shutil,subprocess,datetime
base=Path('/flash/project_465002453/2d5-PRAB-PAPER');backup=base/'attic/before-rf-60kv-20261127'
manifest=json.loads((backup/'rf-update-manifest.json').read_text());before=json.loads((backup/'before-manifest.json').read_text())['files']
assert not (base/'analysis/rf-input-installed-20261127.json').exists(), 'Already installed; inspect instead of applying twice'
for rel,digest in before.items():assert hashlib.sha256((base/rel).read_bytes()).hexdigest()==digest,('Changed since backup',rel)
staging=backup/'rf-staged';assert not staging.exists();staging.mkdir()
with tarfile.open(str(backup/'rf-updated-inputs.tar')) as tar:
 for item in tar.getmembers():assert not item.name.startswith('/') and '..' not in Path(item.name).parts and item.isfile(),item.name
 tar.extractall(str(staging))
for rel,digest in manifest['files'].items():
 src=staging/rel;assert hashlib.sha256(src.read_bytes()).hexdigest()==digest,rel
 dst=base/rel
 if dst.exists() and rel not in before:assert hashlib.sha256(dst.read_bytes()).hexdigest()==digest,('Unexpected existing new file',rel)
changed=[]
try:
 for rel,digest in manifest['files'].items():
  src=staging/rel;dst=base/rel;dst.parent.mkdir(parents=True,exist_ok=True)
  mode=stat.S_IMODE(dst.stat().st_mode) if dst.exists() else 0o660
  temp=dst.with_name('.'+dst.name+'.rf-update');assert not temp.exists(),str(temp)
  shutil.copyfile(str(src),str(temp));os.chmod(str(temp),mode);os.replace(str(temp),str(dst));changed.append(rel)
 for e in [50,70,90]:
  folder=base/('emittance-'+str(e));subprocess.check_call(['sha256sum','--check','SHA256SUMS'],cwd=str(folder));subprocess.check_call(['bash','-n','run.sbatch'],cwd=str(folder))
 for rel,digest in manifest['files'].items():assert hashlib.sha256((base/rel).read_bytes()).hexdigest()==digest,rel
except BaseException:
 for rel in changed:
  if rel in before:shutil.copy2(str(backup/rel),str(base/rel))
 raise
report=dict(status='INSTALLED_INPUTS_ONLY_NOT_RUN',installed_at_UTC=datetime.datetime.utcnow().isoformat()+'Z',backup=str(backup),files=manifest['files'],simulation_jobs_submitted=False,OPALX_executed=False,COF_inputs_unchanged=True)
(base/'analysis/rf-input-installed-20261127.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(status=report['status'],changed_files=len(changed),simulation_jobs_submitted=False,OPALX_executed=False)))
