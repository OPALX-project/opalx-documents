#!/usr/bin/env python3
"""Install only into the new profile root; baseline is read-only."""
from pathlib import Path
import hashlib,json,shutil,subprocess,tarfile
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'geometry-89288ced6-20261129'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'src').exists(), 'Profile source already installed; inspect before restaging'
request=json.loads((BASE/'baseline-request.json').read_text())
source=json.loads((ROOT/'source-provenance.json').read_text())
for name in ['ippl-source.tar.gz','kokkoskernels-source.tar.gz','dependency-provenance.json']:
    shutil.copyfile(BASE/name,ROOT/name)
for name,folder in [('opalx-source.tar.gz','src'),('ippl-source.tar.gz','deps/ippl'),('kokkoskernels-source.tar.gz','deps/kokkoskernels')]:
    assert sha(ROOT/name)==source['archives'][name],name
    dest=ROOT/folder;dest.mkdir(parents=True)
    with tarfile.open(str(ROOT/name))as tar:
        for m in tar.getmembers():assert str((dest/m.name).resolve()).startswith(str(dest.resolve())+'/'),m.name
        tar.extractall(str(dest))
for name,h in request['inputs'].items():
    original=BASE/name;assert sha(original)==h,name
    target=ROOT/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original,target)
(ROOT/'inputs.sha256').write_text(''.join('%s  %s\n'%(h,n)for n,h in sorted(request['inputs'].items())))
(ROOT/'reference-rf-request.json').write_text(json.dumps(request,indent=2)+'\n')
for folder in ['logs','bin']: (ROOT/folder).mkdir(exist_ok=True)
subprocess.run(['sha256sum','--check','workflow.sha256'],cwd=str(ROOT),check=True,stdout=subprocess.DEVNULL)
subprocess.run(['sha256sum','--check','source-files.sha256'],cwd=str(ROOT),check=True,stdout=subprocess.DEVNULL)
subprocess.run(['sha256sum','--check','inputs.sha256'],cwd=str(ROOT),check=True,stdout=subprocess.DEVNULL)
subprocess.run(['python3','verify_dependencies.py'],cwd=str(ROOT),check=True)
print(json.dumps(dict(status='PASS',root=str(ROOT),frozen_inputs=len(request['inputs']),source_fingerprint=source['source_fingerprint'])))
