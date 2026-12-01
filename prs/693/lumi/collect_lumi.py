"""Read-only, content-deduplicated capture of LUMI inputs and workflows."""
from pathlib import Path
import json
import subprocess
import tarfile
import hashlib
import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
HERE = parser.parse_args().output_dir.resolve()
HERE.mkdir(parents=True, exist_ok=True)
REMOTE = r'''
from pathlib import Path
import hashlib,io,json,sys,tarfile,os
root=Path('/flash/project_465002453/2d5-PRAB-PAPER')
suffixes={'.py','.sh','.sbatch','.in','.json','.csv','.md','.patch','.sha256','.txt'}
skip={'src','deps','build','bin','logs','build-validation','__pycache__','.git','reports','outputs','_deps','hardware','captures','traces'}
seen=set();record_keys=set();records=[];cases=[];checks=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
archive=tarfile.open(fileobj=sys.stdout.buffer,mode='w|gz')
def add(case,base,p,expected=None):
    if not p.is_file():
        checks.append(dict(case=case,path=str(p),status='MISSING'));return
    data=p.read_bytes();h=hashlib.sha256(data).hexdigest()
    if expected is not None:
        assert h==expected,(str(p),h,expected)
        checks.append(dict(case=case,path=str(p),status='PASS'))
    key=(case,str(p.relative_to(base)))
    if key in record_keys:return
    record_keys.add(key)
    records.append(dict(case=case,path=str(p.relative_to(base)),origin=str(p),sha256=h,bytes=len(data)))
    if h not in seen:
        info=tarfile.TarInfo('objects/'+h);info.size=len(data);info.mtime=0
        archive.addfile(info,io.BytesIO(data));seen.add(h)
def scan(case,base):
    cases.append(dict(id=case,root=str(base)))
    for directory,dirs,files in os.walk(base):
        dirs[:]=sorted(d for d in dirs if d not in skip and not d.startswith('build')and not (Path(directory)/d).is_symlink())
        for name in sorted(files):
            p=Path(directory)/name
            if not p.is_file()or p.is_symlink():continue
            if p.suffix in suffixes and p.stat().st_size<=2_000_000:add(case,base,p)
    for name in ['request.json','baseline-request.json']:
        p=base/name
        if p.is_file():
            q=json.loads(p.read_text())
            for n,h in q.get('inputs',{}).items():add(case,base,base/n,h)
def active():
    case='active';cases.append(dict(id=case,root=str(root)))
    for name in ['README.md','lattice.in',*[f'emittance-{e}-particles.dat'for e in [50,70,90]]]:add(case,root,root/name)
    for e in [50,70,90]:
        for p in sorted((root/f'emittance-{e}').iterdir()):
            if p.is_file()and(p.suffix in suffixes or p.name in ['SHA256SUMS','reference-path.dat']):add(case,root,p)
    for p in sorted((root/'analysis').iterdir()):
        if p.is_file()and(p.suffix in suffixes or p.suffix=='.npz' or p.name=='dba-nafflib-source.tar.gz'):add(case,root,p)
active()
for base in sorted((root/'analysis/benchmarks').iterdir()):
    if base.is_dir():scan(base.name,base)
payload=json.dumps(dict(schema=1,captured='2026-12-01',project_root=str(root),cases=cases,files=records,input_checks=checks,unique_contents=len(seen)),indent=2).encode()
info=tarfile.TarInfo('capture.json');info.size=len(payload);info.mtime=0;archive.addfile(info,io.BytesIO(payload));archive.close()
'''

archive = HERE / 'lumi-capture.tar.gz'
with archive.open('wb') as output:
    result = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15',
                             '-o', 'ControlPath=none', 'lumi', 'python3 -'], input=REMOTE.encode(),
                            stdout=output, stderr=subprocess.PIPE, timeout=180)
(HERE / 'collection.stderr.log').write_bytes(result.stderr)
result.check_returncode()
with tarfile.open(archive) as source:
    capture = json.loads(source.extractfile('capture.json').read())
    for member in source:
        if member.name.startswith('objects/'):
            assert hashlib.sha256(source.extractfile(member).read()).hexdigest() == member.name.split('/')[-1]
(HERE / 'capture.json').write_text(json.dumps(capture, indent=2) + '\n')
print(json.dumps(dict(bytes=archive.stat().st_size, cases=len(capture['cases']),
                     logical_files=len(capture['files']), unique_contents=capture['unique_contents'],
                     input_checks=len(capture['input_checks']), status='PASS')))
