from pathlib import Path
import hashlib,json,subprocess,tarfile,sys
R=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/scratch-reuse-89288ced6-20261130')
if(R/'jobs.json').exists():print((R/'jobs.json').read_text());sys.exit(0)
p=R/'lumi-bundle.tar.gz';assert hashlib.sha256(p.read_bytes()).hexdigest()=='0ccced8e5e0ef9c5b81ad451fb68e4c9c635bbd05bddd91ff1d2c95df8b36abf'
if not(R/'src').exists():
 with tarfile.open(p)as t:
  for m in t.getmembers():assert m.isfile()and not Path(m.name).is_absolute()and '..'not in Path(m.name).parts
  t.extractall(R)
 subprocess.run(['python3','stage_remote.py'],cwd=str(R),check=True)
for name in ['workflow.sha256','source-files.sha256','inputs.sha256']:
 subprocess.run(['sha256sum','--check',name],cwd=str(R),stdout=subprocess.DEVNULL,check=True)
build=subprocess.check_output(['sbatch','--parsable',str(R/'build.sbatch')],universal_newlines=True).strip();assert build.isdigit()
# Save build ID immediately so a transport interruption cannot duplicate it.
jobs=dict(root=str(R),build_job=int(build),reference_job=24147655,emittance=50,ranks=1,gpus=1,profiling=True)
(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
profile=subprocess.check_output(['sbatch','--parsable','--dependency=afterok:'+build,str(R/'run.sbatch')],universal_newlines=True).strip();assert profile.isdigit()
jobs['profile_job']=int(profile);(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');print(json.dumps(jobs))
