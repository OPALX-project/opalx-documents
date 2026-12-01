from pathlib import Path
import hashlib,json,subprocess,tarfile,shutil
R=Path(__file__).resolve().parent;B=R.parent/'whole-profile-89288ced6-20261130'
j=json.loads((R/'jobs.json').read_text());assert all(k in j for k in ['build_job','profile_job','clean_job'])
accounting=subprocess.check_output(['sacct','-X','-j',','.join(str(j[k])for k in ['build_job','profile_job','clean_job']),'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed,NodeList'],universal_newlines=True)
for k in ['build_job','profile_job','clean_job']:assert str(j[k])+'|COMPLETED|0:0|'in accounting
files=[];raw=[]
for k in ['profile_job','clean_job']:
 job=j[k];out=R/('analysis/results/tracker-opt-50-%s'%job);run=R/('emittance-50/outputs/smok-%s'%job)
 d=json.loads((out/'profile-validation.json').read_text());assert d['status']=='PASS'
 assert d['profiling']==(k=='profile_job')
 (out/'slurm-accounting.txt').write_text(accounting)
 files += [p for p in out.rglob('*')if p.is_file()and p.name not in ['SHA256SUMS','evidence-SHA256SUMS']]
 files += [run/n for n in ['timing.dat','run.log','run.stderr','benchmark.in','case.json','binary.sha256','source-provenance.json','COMPLETED','slurm-job.txt','profiling-environment.txt','modules.txt']]
 for p in sorted(run.iterdir()):
  if p.suffix in ['.h5','.stat']:
   raw.append(dict(job=job,file=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
for kind,job in [('profile',24150282),('clean',24150636)]:
 ref=R/('analysis/reference-'+kind);ref.mkdir(exist_ok=True)
 for p,n in [(B/('analysis/results/whole-profile-50-%s/profile-validation.json'%job),'profile-validation.json'),(B/('emittance-50/outputs/smok-%s/timing.dat'%job),'timing.dat'),(B/('emittance-50/outputs/smok-%s/run.log'%job),'run.log')]:shutil.copyfile(p,ref/n)
 files += list(ref.iterdir())
(R/'analysis/raw-evidence-index.json').write_text(json.dumps(raw,indent=2)+'\n');files.append(R/'analysis/raw-evidence-index.json')
files += [R/n for n in ['jobs.json','source-provenance.json','source-files.sha256','build-validation.json','baseline-request.json','inputs.sha256','workflow.sha256','build.sbatch','run.sbatch','configure.sh','publish_build.py','validate_profile.py','collect_remote.py']]
files += list((R/'build-validation').glob('*/run.log'))
files += list((R/'known-baseline-failure').rglob('*.json'))
files += [R/'build/CMakeCache.txt',R/'build/src/CMakeFiles/opalx.dir/flags.make']
files += list((R/'logs').glob('*.log'))
files += [R/'src'/n for n in json.loads((R/'source-provenance.json').read_text())['task_changed_files']]
files=sorted(set(files));manifest=R/'analysis/evidence-SHA256SUMS'
manifest.write_text(''.join('%s  %s\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(R))for p in files))
archive=R/'evidence-bundle.tar.gz'
with tarfile.open(archive,'w:gz')as t:
 for p in files+[manifest]:t.add(p,arcname=str(p.relative_to(R)),recursive=False)
print(json.dumps(dict(status='PASS',archive=str(archive),sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),files=len(files),raw_files=len(raw))))
