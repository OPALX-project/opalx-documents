#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,shutil,subprocess,tarfile
ROOT=Path(__file__).resolve().parent;BASE=ROOT.parent/'enge-recurrence-89288ced6-20261130'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=json.loads((ROOT/'jobs.json').read_text());job=jobs['profile_job']
OUT=ROOT/('analysis/results/scratch-reuse-50-%s'%job)
report=json.loads((OUT/'profile-validation.json').read_text());assert report['status']=='PASS'and report['profiling']
build=json.loads((ROOT/'build-validation.json').read_text());assert build['status']=='PASS'
for key in ['source_fingerprint','binary_sha256']:assert build[key]==report[key]
accounting=subprocess.check_output(['sacct','-X','-j','%s,%s'%(jobs['build_job'],job),'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed'],universal_newlines=True)
for jid in [jobs['build_job'],job]:assert '%s|COMPLETED|0:0|'%jid in accounting
(OUT/'slurm-accounting.txt').write_text(accounting)
run=ROOT/('emittance-50/outputs/smok-%s'%job);oldrun=BASE/'emittance-50/outputs/smok-24147655'
ref=OUT/'reference';ref.mkdir(exist_ok=True)
for p,name in [(BASE/'analysis/results/enge-recurrence-50-24147655/profile-validation.json','profile-validation.json'),(oldrun/'timing.dat','timing.dat'),(BASE/'source-provenance.json','source-provenance.json'),(BASE/'build-validation.json','build-validation.json')]:shutil.copyfile(p,ref/name)
raw=[]
for label,folder in [('scratch-reuse-profile',run),('enge-recurrence-profile-baseline',oldrun)]:
 for p in sorted(folder.iterdir()):
  if p.suffix in ['.h5','.stat']or p.name in ['timing.dat','benchmark.in','case.json']:
   raw.append(dict(case=label,file=str(p),bytes=p.stat().st_size,sha256=sha(p)))
(OUT/'raw-evidence-index.json').write_text(json.dumps(raw,indent=2)+'\n')
files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name not in ['SHA256SUMS','evidence-SHA256SUMS'])
files += [ROOT/n for n in ['jobs.json','source-provenance.json','source-files.sha256','build-validation.json','baseline-request.json','inputs.sha256','workflow.sha256','build.sbatch','run.sbatch','configure.sh','publish_build.py','validate_profile.py','collect_remote.py']]
files += [run/n for n in ['timing.dat','benchmark.in','case.json','COMPLETED','binary.sha256','source-provenance.json','slurm-job.txt','run.stderr','run.log','modules.txt','profiling-environment.txt']]
files += sorted((ROOT/'build-validation').glob('*/run.log'))
files += [ROOT/'build/CMakeCache.txt']
for name in ['configure','compile','build','run']:
 p=ROOT/('logs/%s-%s.log'%(name,job if name=='run'else jobs['build_job']))
 if p.exists():files.append(p)
for name in json.loads((ROOT/'source-provenance.json').read_text())['task_changed_files']:files.append(ROOT/'src'/name)
files += sorted(p for p in (ROOT/'failed-attempts').rglob('*')if p.is_file())
manifest=OUT/'evidence-SHA256SUMS';manifest.write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(ROOT))for p in files))
archive=Path('/tmp/prab-scratch-reuse-%s-evidence.tar.gz'%job)
with tarfile.open(str(archive),'w:gz')as t:
 for p in files+[manifest]:t.add(str(p),arcname=str(p.relative_to(ROOT)),recursive=False)
print(json.dumps(dict(status='PASS',archive=str(archive),sha256=sha(archive),files=len(files),raw_files=len(raw))))
