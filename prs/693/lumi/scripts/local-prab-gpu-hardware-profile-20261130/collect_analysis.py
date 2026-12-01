from pathlib import Path
import subprocess,json,hashlib,tarfile,shlex
L=Path(__file__).resolve().parent
code='''from pathlib import Path
import json,hashlib,tarfile,subprocess
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130');A=R/'analysis'
assert json.loads((A/'summary.json').read_text())['status']=='PASS'
ids=['24158121','24158222','24158269']
accounting=subprocess.check_output(['sacct','-j',','.join(ids),'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed,NodeList'],universal_newlines=True)
for j in ids:
 row=next(x.split('|')for x in accounting.splitlines()if x.split('|')[0]==j);assert row[1]=='COMPLETED'and row[2]=='0:0',row
(A/'slurm-accounting.txt').write_text(accounting)
files=[p for p in A.iterdir()if p.is_file()]
files += [R/n for n in ['request.json','profile_runner.py','telemetry.py','telemetry_v2.py','memory_runner.py','occupancy_runner.py','analyse_remote.py','profile.sbatch','memory.sbatch','occupancy.sbatch','profile-state.json','memory-state.json','occupancy-state.json','workflow.sha256','memory-workflow.sha256','occupancy-workflow.sha256','rocprofv3-help.txt']]
files += list((R/'logs').glob('*.log'))+list((R/'logs').glob('*.txt'))
manifest=R/'analysis-evidence.sha256';manifest.write_text(''.join('%s  %s\\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(R))for p in sorted(files)))
archive=R/'analysis-evidence.tar.gz'
with tarfile.open(archive,'w:gz')as t:
 for p in sorted(files)+[manifest]:t.add(p,arcname=str(p.relative_to(R)))
receipt=dict(status='PASS',path=str(archive),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),bytes=archive.stat().st_size,files=len(files)+1)
(R/'analysis-collection.json').write_text(json.dumps(receipt,indent=2)+'\\n');print('ARCHIVE='+json.dumps(receipt),flush=True)
'''
args=['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi']
p=subprocess.run([*args,'python3 -'],input=code,text=True,capture_output=True,timeout=90)
(L/'collection.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-1800:],flush=True);p.check_returncode()
receipt=json.loads(next(x[8:]for x in p.stdout.splitlines()if x.startswith('ARCHIVE=')));(L/'collection-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
archive=L/'analysis-evidence.tar.gz'
with archive.open('wb')as f:p=subprocess.run([*args,shlex.join(['cat',receipt['path']])],stdout=f,stderr=subprocess.PIPE,timeout=180)
p.check_returncode();assert hashlib.sha256(archive.read_bytes()).hexdigest()==receipt['sha256']
O=L/'evidence';O.mkdir(exist_ok=True)
with tarfile.open(archive)as t:
 for m in t.getmembers():assert m.isfile()and not Path(m.name).is_absolute()and'..'not in Path(m.name).parts
 t.extractall(O)
for line in (O/'analysis-evidence.sha256').read_text().splitlines():
 h,n=line.split('  ',1);assert hashlib.sha256((O/n).read_bytes()).hexdigest()==h,n
for line in (O/'analysis/SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1);assert hashlib.sha256((O/'analysis'/n).read_bytes()).hexdigest()==h,n
print('PASS: all compact evidence and producer hashes verified.',flush=True)
