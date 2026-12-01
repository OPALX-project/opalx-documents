from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parent;digest=hashlib.sha256((R/'summary.tar.gz').read_bytes()).hexdigest()
code='''from pathlib import Path
import hashlib,tarfile,json
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/whole-profile-89288ced6-20261130');p=r/'summary-bundle.tar.gz'
assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED
out=r/'summary';out.mkdir(exist_ok=True)
with tarfile.open(p)as t:
 for m in t.getmembers():assert m.isfile()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts
 t.extractall(out)
lines=(out/'summary-SHA256SUMS').read_text().splitlines()
for l in lines:
 h,n=l.split('  ',1);assert hashlib.sha256((out/n).read_bytes()).hexdigest()==h,n
p.unlink()
print(json.dumps(dict(status='PASS',root=str(out),files=len(lines),archive_sha256=EXPECTED)))
'''.replace('EXPECTED',repr(digest))
subprocess.run(['scp','-o','ControlPath=/tmp/prab-whole-profile-%C',str(R/'summary.tar.gz'),'lumi:/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/whole-profile-89288ced6-20261130/summary-bundle.tar.gz'],timeout=120,check=True)
p=subprocess.run(['ssh','-o','ControlPath=/tmp/prab-whole-profile-%C','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=55,check=False)
(R/'publish.log').write_text(p.stdout+'\n'+p.stderr);print(p.stdout[-1200:]);print(p.stderr[-1200:]);p.check_returncode()
receipt=json.loads(p.stdout.strip().splitlines()[-1]);(R/'summary-publish.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
