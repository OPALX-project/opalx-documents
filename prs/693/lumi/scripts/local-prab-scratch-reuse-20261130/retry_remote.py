from pathlib import Path
import hashlib,json,shutil,subprocess,tarfile
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/scratch-reuse-89288ced6-20261130')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=json.loads((r/'jobs.json').read_text())
if jobs.get('previous_build_job')==24148252:
 print(json.dumps(jobs));raise SystemExit(0)
assert jobs['build_job']==24148252 and jobs['profile_job']==24148253
assert (r/'failed-attempts/fixture-recursion/reason.json').exists()
state=subprocess.check_output(['sacct','-X','-j','24148252,24148253','-n','-P','--format=JobID,State'],universal_newlines=True)
assert 'RUNNING'not in state and 'PENDING'not in state,state
subprocess.run(['sha256sum','--check','source-files.sha256'],cwd=str(r),stdout=subprocess.DEVNULL,check=True)
bundle=r/'retry-bundle.tar.gz';assert sha(bundle)=='3fab2e446b4fdf030a191ec639d235de8731df63ad0257df39599d1e35b3f8e8'
stage=r/'retry-stage';stage.mkdir()
with tarfile.open(bundle)as t:
 for m in t.getmembers():assert m.isfile()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts
 t.extractall(stage)
def hashes(p):return {line.split('  ',1)[1]:line.split('  ',1)[0]for line in p.read_text().splitlines()}
old=hashes(r/'source-files.sha256');new=hashes(stage/'source-files.sha256');changed=[n for n in new if new[n]!=old.get(n)]
assert changed==['src/unit_tests/AbsBeamline/TestScalingFFAMagnet.cpp'],changed
with tarfile.open(stage/'opalx-source.tar.gz')as t:
 name='unit_tests/AbsBeamline/TestScalingFFAMagnet.cpp';data=t.extractfile(name).read();assert hashlib.sha256(data).hexdigest()==new['src/'+name]
 (r/'src'/name).write_bytes(data)
for p in stage.rglob('*'):
 if p.is_file():
  dest=r/p.relative_to(stage);dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists()or sha(dest)!=sha(p):shutil.copyfile(p,dest)
for name in ['workflow.sha256','source-files.sha256','inputs.sha256']:
 subprocess.run(['sha256sum','--check',name],cwd=str(r),stdout=subprocess.DEVNULL,check=True)
subprocess.run(['python3','verify_dependencies.py'],cwd=str(r),check=True)
build=subprocess.check_output(['sbatch','--parsable',str(r/'build.sbatch')],universal_newlines=True).strip();assert build.isdigit()
jobs=dict(root=str(r),build_job=int(build),reference_job=24147655,previous_build_job=24148252,previous_profile_job=24148253,emittance=50,ranks=1,gpus=1,profiling=True)
(r/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
profile=subprocess.check_output(['sbatch','--parsable','--dependency=afterok:'+build,str(r/'run.sbatch')],universal_newlines=True).strip();assert profile.isdigit()
jobs['profile_job']=int(profile);(r/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');print(json.dumps(jobs))
