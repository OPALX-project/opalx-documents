#!/usr/bin/env python3
"""Collect validated post-skip profile evidence without moving large raw outputs."""
from pathlib import Path
import hashlib,json,subprocess,tarfile
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=json.loads((TASK/'jobs.json').read_text());job=jobs['profile_job']
OUT=ROOT/('analysis/results/post-skip-profile-50-%s'%job)
report=json.loads((OUT/'profile-validation.json').read_text());assert report['status']=='PASS' and report['profiling']
build=json.loads((ROOT/'build-validation.json').read_text());assert build['status']=='PASS'
assert build['binary_sha256']==jobs['binary_sha256']==report['binary_sha256']
accounting=subprocess.check_output(['sacct','-X','-j','%s,%s'%(jobs['build_job'],job),'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed'],universal_newlines=True)
for jid in [jobs['build_job'],job]:assert '%s|COMPLETED|0:0|'%jid in accounting
(OUT/'slurm-accounting.txt').write_text(accounting)
run=ROOT/('emittance-50/outputs/smok-%s'%job);oldrun=ROOT/'emittance-50/outputs/smok-24146147'
raw=[]
for label,folder in [('profile',run),('same-binary-clean',oldrun)]:
 for p in sorted(folder.iterdir()):
  if p.suffix in ['.h5','.stat']or p.name in ['timing.dat','benchmark.in','case.json']:
   raw.append(dict(case=label,file=str(p),bytes=p.stat().st_size,sha256=sha(p)))
(OUT/'raw-evidence-index.json').write_text(json.dumps(raw,indent=2)+'\n')
files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name not in ['SHA256SUMS','evidence-SHA256SUMS'])
files += [TASK/n for n in ['jobs.json','request.json','workflow.sha256','run.sbatch','validate_profile.py','collect_remote.py']]
files += [ROOT/n for n in ['source-provenance.json','source-files.sha256','build-validation.json','baseline-request.json','inputs.sha256','workflow.sha256']]
files += [run/n for n in ['timing.dat','benchmark.in','case.json','COMPLETED','binary.sha256','source-provenance.json','slurm-job.txt','run.stderr','run.log','modules.txt','profiling-environment.txt']]
files += [ROOT/'analysis/results/field-skips-50-24146147/skip-validation.json',oldrun/'timing.dat']
files += sorted((ROOT/'build-validation').glob('*/run.log'))
files += [ROOT/'build/CMakeCache.txt',TASK/('logs/run-%s.log'%job)]
for name in json.loads((ROOT/'source-provenance.json').read_text())['task_changed_files']:files.append(ROOT/'src'/name)
manifest=OUT/'evidence-SHA256SUMS';manifest.write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(ROOT))for p in files))
archive=Path('/tmp/prab-post-skip-profile-%s-evidence.tar.gz'%job)
with tarfile.open(str(archive),'w:gz')as t:
 for p in files+[manifest]:t.add(str(p),arcname=str(p.relative_to(ROOT)),recursive=False)
print(json.dumps(dict(status='PASS',archive=str(archive),sha256=sha(archive),files=len(files),raw_files=len(raw))))
