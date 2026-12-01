"""Collect SHA-verified compact analysis evidence, retaining large records/fits on LUMI."""
from pathlib import Path
import json,subprocess,hashlib,base64,tarfile,io
L=Path(__file__).resolve().parent;J=json.loads((L/'jobs.json').read_text());W=J['workspace']
code='''from pathlib import Path
import json,hashlib,tarfile,base64,subprocess,io
W=Path(WORKSPACE);R=W.parent.parent;O=W/'results';report=json.loads((O/'comparison-summary.json').read_text());assert report['status']in ['PASS','COMPLETE_WITH_PHYSICS_FAILURES'] and report['fit_status']=='PASS'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();manifest={}
for line in(O/'SHA256SUMS').read_text().splitlines():h,n=line.split('  ',1);manifest[n]=h
included=[]
for n,h in manifest.items():
 p=O/n
 if p.suffix in ['.json','.csv','.py','.png','.pdf'] or (p.suffix=='.npz' and p.name.startswith(('calibration-signals','serial-check'))):
  assert sha(p)==h,n;included.append((p,'results/'+n))
for n in ['analyse_100turn.py','adapted-verify_run.py','adapted-longitudinal_checks.py','adapted-fit_all_naff.py','analysis.sbatch','analysis-cpu.sbatch','workflow.sha256','jobs.json','state.json','cpu-partition-test.log','analysis.sbatch.24171585','analysis-cpu.sbatch.24171585','workflow.sha256.24171585','analyse_100turn.py.24171677','workflow.sha256.24171677','state.json.24171677','analyse_100turn.py.24171717','workflow.sha256.24171717','state.json.24171717','replay_saved_signals.py','audit_results.py','logs/naff100-JOB.log','logs/naff100-24171585.log','logs/naff100-24171677.log','logs/naff100-24171717.log']:
 p=W/n
 if p.exists():included.append((p,n))
for n in ['baseline-request.json','inputs.sha256','source-provenance.json','dependency-provenance.json']:included.append((R/n,'production/'+n))
for p in (R/'postprocess-helpers').glob('*.py'):included.append((p,'postprocess-helpers/'+p.name))
a=subprocess.check_output(['sacct','-X','-j','JOB','--format=JobID,State,ExitCode,Elapsed,NodeList','-P'],universal_newlines=True);assert 'JOB|COMPLETED|0:0'in a;(W/'accounting.txt').write_text(a);included.append((W/'accounting.txt','accounting.txt'))
with tarfile.open(str(W/'compact-evidence.tar.gz'),'w:gz')as t:
 for p,n in included:t.add(str(p),arcname=n)
 b=json.dumps(dict(full_results_manifest=manifest,included={n:sha(p)for p,n in included}),indent=2).encode();i=tarfile.TarInfo('collection-manifest.json');i.size=len(b);t.addfile(i,io.BytesIO(b))
b=(W/'compact-evidence.tar.gz').read_bytes();print('ARCHIVE='+json.dumps(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),base64=base64.b64encode(b).decode())),flush=True)
'''.replace('WORKSPACE',repr(W)).replace('JOB',J['analysis_job'])
x=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=10','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=2','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=180)
(L/'collection.log').write_text(x.stderr);x.check_returncode();a=json.loads(next(line[8:]for line in x.stdout.splitlines()if line.startswith('ARCHIVE=')));b=base64.b64decode(a.pop('base64'));assert len(b)==a['bytes'] and hashlib.sha256(b).hexdigest()==a['sha256'];(L/'compact-evidence.tar.gz').write_bytes(b)
E=L/'evidence';E.mkdir(exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz')as t:
 for m in t.getmembers():assert m.isfile() and not Path(m.name).is_absolute() and '..'not in Path(m.name).parts
 t.extractall(E)
m=json.loads((E/'collection-manifest.json').read_text())
for n,h in m['included'].items():assert hashlib.sha256((E/n).read_bytes()).hexdigest()==h,n
for n,h in m['full_results_manifest'].items():
 p=E/'results'/n
 if p.exists():assert hashlib.sha256(p.read_bytes()).hexdigest()==h,n
(L/'collection-receipt.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a),flush=True)
