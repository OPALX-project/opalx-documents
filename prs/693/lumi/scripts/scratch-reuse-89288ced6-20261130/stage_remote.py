#!/usr/bin/env python3
"""Install frozen inputs and sources into this new campaign only."""
from pathlib import Path
import hashlib,json,shutil,subprocess,tarfile
ROOT=Path(__file__).resolve().parent;BASE=ROOT.parent/'enge-recurrence-89288ced6-20261130'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'src').exists(),'Source already staged; inspect rather than overwrite'
source=json.loads((ROOT/'source-provenance.json').read_text())
request=json.loads((BASE/'baseline-request.json').read_text())
assert request['source_fingerprint']==source['parent_source_fingerprint']
for name in ['ippl-source.tar.gz','kokkoskernels-source.tar.gz','dependency-provenance.json']:
    shutil.copyfile(BASE/name,ROOT/name)
for name,folder in [('opalx-source.tar.gz','src'),('ippl-source.tar.gz','deps/ippl'),('kokkoskernels-source.tar.gz','deps/kokkoskernels')]:
    assert sha(ROOT/name)==source['archives'][name]
    dest=ROOT/folder;dest.mkdir(parents=True)
    with tarfile.open(str(ROOT/name))as t:
        for m in t.getmembers():
            assert not m.issym()and not m.islnk()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts,m.name
        t.extractall(str(dest))
for name,digest in request['inputs'].items():
    assert sha(BASE/name)==digest,name
    dest=ROOT/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(BASE/name,dest)
(ROOT/'inputs.sha256').write_text(''.join('%s  %s\n'%(h,n)for n,h in sorted(request['inputs'].items())))
(ROOT/'reference-rf-request.json').write_text(json.dumps(request,indent=2)+'\n')
for name in ['logs','bin']:(ROOT/name).mkdir(exist_ok=True)
for name in ['workflow.sha256','source-files.sha256','inputs.sha256']:
    subprocess.run(['sha256sum','--check',name],cwd=str(ROOT),stdout=subprocess.DEVNULL,check=True)
subprocess.run(['python3','verify_dependencies.py'],cwd=str(ROOT),check=True)
print(json.dumps(dict(status='PASS',root=str(ROOT),source_fingerprint=source['source_fingerprint'],frozen_inputs=len(request['inputs']))))
