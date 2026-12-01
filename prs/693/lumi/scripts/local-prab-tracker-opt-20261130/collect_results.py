from pathlib import Path
import json,subprocess,hashlib,tarfile,shlex
R=Path(__file__).resolve().parent;j=json.loads((R/'jobs.json').read_text());root=j['root']
p=subprocess.run(['ssh','-o','ControlPath=/tmp/prab-tracker-opt-%C','lumi','cd '+shlex.quote(root)+' && python3 collect_remote.py'],text=True,capture_output=True,timeout=180)
(R/'collection.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);p.check_returncode()
receipt=json.loads(p.stdout.strip().splitlines()[-1]);assert receipt['status']=='PASS'
subprocess.run(['scp','-o','ControlPath=/tmp/prab-tracker-opt-%C','lumi:'+receipt['archive'],str(R/'evidence.tar.gz')],check=True,timeout=180)
assert hashlib.sha256((R/'evidence.tar.gz').read_bytes()).hexdigest()==receipt['sha256']
e=R/'evidence';e.mkdir(exist_ok=True)
with tarfile.open(R/'evidence.tar.gz')as t:
 for m in t.getmembers():assert m.isfile()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts
 t.extractall(e)
lines=(e/'analysis/evidence-SHA256SUMS').read_text().splitlines()
for line in lines:
 h,n=line.split('  ',1);assert hashlib.sha256((e/n).read_bytes()).hexdigest()==h,n
assert len(lines)==receipt['files']
receipt['verified_files']=len(lines);(R/'collection-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
