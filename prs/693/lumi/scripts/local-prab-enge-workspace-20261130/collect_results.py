"""Fetch only compact, SHA-verified evidence; leave raw captures on LUMI."""
from pathlib import Path
import subprocess,json,base64,hashlib,tarfile,io
L=Path(__file__).resolve().parent;R=json.loads((L/'jobs.json').read_text())['root']
script='''from pathlib import Path
import hashlib,base64,json
R=Path(ROOT);p=R/'comparison-evidence.tar.gz'
b=p.read_bytes();print('ARCHIVE='+json.dumps(dict(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),base64=base64.b64encode(b).decode())))
'''.replace('ROOT',repr(R))
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=script,text=True,capture_output=True,timeout=120);p.check_returncode()
x=json.loads(next(line[8:]for line in p.stdout.splitlines()if line.startswith('ARCHIVE=')));b=base64.b64decode(x.pop('base64'));assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];(L/'comparison-evidence.tar.gz').write_bytes(b)
O=L/'evidence';O.mkdir(exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz')as t:
 for m in t.getmembers():assert m.isfile() and not Path(m.name).is_absolute() and '..'not in Path(m.name).parts
 t.extractall(O)
for line in(O/'analysis/SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);assert hashlib.sha256((O/'analysis'/n).read_bytes()).hexdigest()==h,n
manifest=json.loads((L/'changed-files.json').read_text())
for n,h in manifest.items():assert hashlib.sha256((L.parent.parent/n).read_bytes()).hexdigest()==h,n
(L/'collection-receipt.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x),flush=True)
