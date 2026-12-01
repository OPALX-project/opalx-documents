#!/usr/bin/env python3
"""Collect small evidence only after both this build and profile passed."""
from pathlib import Path
import hashlib,json,subprocess,tarfile
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'hierarchy-opt-89288ced6-20261129'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
jobs=json.loads((ROOT/'jobs.json').read_text());job=jobs['run_job']
OUT=ROOT/('analysis/results/field-skips-50-%s'%job)
report=json.loads((OUT/'skip-validation.json').read_text());assert report['status']=='PASS'
assert json.loads((ROOT/'build-validation.json').read_text())['status']=='PASS'
accounting=subprocess.check_output(['sacct','-j','%s,%s'%(jobs['build_job'],job),'--noheader','--parsable2','--format=JobID,State,ExitCode,Elapsed'],universal_newlines=True)
for jid in [jobs['build_job'],job]:assert '%s|COMPLETED|0:0|'%jid in accounting
(OUT/'slurm-accounting.txt').write_text(accounting)
run=ROOT/('emittance-50/outputs/smok-%s'%job);oldrun=BASE/'emittance-50/outputs/smok-24140990'
raw=[]
for label,folder in [('profile',run),('reference',oldrun)]:
    for p in sorted(folder.iterdir()):
        if p.suffix in ['.h5','.stat']or p.name in ['timing.dat','benchmark.in','case.json']:
            raw.append(dict(case=label,file=str(p),bytes=p.stat().st_size,sha256=sha(p)))
(OUT/'raw-evidence-index.json').write_text(json.dumps(raw,indent=2)+'\n')
files=sorted(p for p in OUT.rglob('*')if p.is_file()and p.name not in ['SHA256SUMS','evidence-SHA256SUMS'])
files += [ROOT/n for n in ['jobs.json','source-provenance.json','source-files.sha256','build-validation.json','baseline-request.json','inputs.sha256','workflow.sha256','build.sbatch','run.sbatch','configure.sh','publish_build.py','validate_run.py','collect_remote.py']]
files += [run/n for n in ['timing.dat','benchmark.in','case.json','COMPLETED','binary.sha256','source-provenance.json','slurm-job.txt','run.stderr','run.log','modules.txt']]
files += sorted((ROOT/'build-validation').glob('*/run.log'))
files += [ROOT/'build/CMakeCache.txt',ROOT/('logs/configure-%s.log'%jobs['build_job']),ROOT/('logs/compile-%s.log'%jobs['build_job']),ROOT/('logs/build-modules-%s.txt'%jobs['build_job'])]
if (ROOT/'scheduling-notes.json').exists():files.append(ROOT/'scheduling-notes.json')
files += sorted(p for p in (ROOT/'failed-attempts').rglob('*')if p.is_file())
if jobs.get('previous_build_job'):
    for prefix,suffix in [('configure','log'),('compile','log'),('build','log'),('build-modules','txt')]:
        p=ROOT/('logs/%s-%s.%s'%(prefix,jobs['previous_build_job'],suffix))
        if p.exists():files.append(p)
for name in json.loads((ROOT/'source-provenance.json').read_text())['task_changed_files']:
    files.append(ROOT/'src'/name)
manifest=OUT/'evidence-SHA256SUMS'
manifest.write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(ROOT))for p in files))
archive=Path('/tmp/prab-field-skips-%s-evidence.tar.gz'%job)
with tarfile.open(str(archive),'w:gz')as t:
    for p in files+[manifest]:t.add(str(p),arcname=str(p.relative_to(ROOT)),recursive=False)
print(json.dumps(dict(status='PASS',archive=str(archive),sha256=sha(archive),files=len(files),raw_files=len(raw))))
