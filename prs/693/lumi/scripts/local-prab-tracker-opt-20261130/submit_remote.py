from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parent
sha=hashlib.sha256((R/'lumi-bundle.tar.gz').read_bytes()).hexdigest()
code='''from pathlib import Path
import hashlib,json,subprocess,tarfile
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/tracker-opt-89288ced6-20261130')
if (R/'jobs.json').exists():
 print('JOBS='+json.dumps(json.loads((R/'jobs.json').read_text())));raise SystemExit(0)
assert hashlib.sha256((R/'lumi-bundle.tar.gz').read_bytes()).hexdigest()==BUNDLE_SHA
with tarfile.open(R/'lumi-bundle.tar.gz') as t:
 for m in t.getmembers():assert m.isfile()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts
 t.extractall(R)
if not(R/'src').exists():subprocess.run(['python3','stage_remote.py'],cwd=R,check=True)
for n in ['workflow.sha256','source-files.sha256','inputs.sha256']:
 subprocess.run(['sha256sum','--check',n],cwd=R,stdout=subprocess.DEVNULL,check=True)
j=dict(root=str(R),reference_profile_job=24150282,reference_clean_job=24150636,emittance=50,ranks=1,gpus=1)
b=subprocess.check_output(['sbatch','--parsable',str(R/'build.sbatch')],universal_newlines=True).strip();assert b.isdigit()
j['build_job']=int(b);(R/'jobs.json').write_text(json.dumps(j,indent=2)+'\\n')
for name,mode in [('profile_job','1'),('clean_job','0')]:
 job=subprocess.check_output(['sbatch','--parsable','--dependency=afterok:'+b,'--export=ALL,PROFILE_MODE='+mode,str(R/'run.sbatch')],universal_newlines=True).strip();assert job.isdigit()
 j[name]=int(job);(R/'jobs.json').write_text(json.dumps(j,indent=2)+'\\n')
print('JOBS='+json.dumps(j))
'''.replace('BUNDLE_SHA',repr(sha))
p=subprocess.run(['ssh','-o','ControlPath=/tmp/prab-tracker-opt-%C','-o','BatchMode=yes','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=180)
(R/'submission.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr)
print(p.stdout[-2200:]);print(p.stderr[-400:]);p.check_returncode()
line=[x for x in p.stdout.splitlines()if x.startswith('JOBS=')][-1]
(R/'jobs.json').write_text(json.dumps(json.loads(line[5:]),indent=2)+'\n')
