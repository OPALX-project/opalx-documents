from pathlib import Path
import hashlib,json,tarfile,shutil
base=Path('/flash/project_465002453/2d5-PRAB-PAPER')
archive=base/'attic/before-rf-60kv-20261127'
assert not archive.exists(),str(archive)
files=['lattice.in','README.md','cleanup-manifest.json','analysis/SHA256SUMS']
for e in (50,70,90):
 files += [f'emittance-{e}-particles.dat',f'analysis/emittance-{e}-source-labels.npz']
 for ext in ['in','json']:
  for mode in (['cof','prod','smok','zero'] if ext=='in' else ['prod','smok','zero']):files.append(f'emittance-{e}/emittance-{e}-{mode}.{ext}')
 files += [f'emittance-{e}/README.md',f'emittance-{e}/SHA256SUMS',f'emittance-{e}/run.sbatch']
archive.mkdir()
manifest={}
for rel in files:
 p=base/rel;assert p.is_file(),rel
 dst=archive/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
 manifest[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
record=dict(status='BACKUP_ONLY_NO_RUNS',files=manifest,archive=str(archive))
(archive/'before-manifest.json').write_text(json.dumps(record,indent=2)+'\n')
with tarfile.open(str(archive/'inputs-before.tar'),'w') as tar:
 for rel in files:tar.add(str(archive/rel),arcname=rel)
 tar.add(str(archive/'before-manifest.json'),arcname='before-manifest.json')
print(json.dumps(dict(archive=str(archive),file_count=len(files),tar_sha256=hashlib.sha256((archive/'inputs-before.tar').read_bytes()).hexdigest())))
