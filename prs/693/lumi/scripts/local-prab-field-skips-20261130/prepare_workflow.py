#!/usr/bin/env python3
"""Freeze only tested skips on the instrumented parent, preserving unrelated edits."""
from pathlib import Path
import hashlib,json,shutil,tarfile
REPO=Path('/Users/adelmann/git/opalx');OUT=Path(__file__).resolve().parent
BASE=REPO/'output/prab-external-timers-20261130/lumi-profile/lumi'
OLDROOT='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/external-timers-89288ced6-20261130'
ROOT=OLDROOT.rsplit('/',1)[0]+'/field-skips-89288ced6-20261130'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stage=OUT/'lumi';stage.mkdir(exist_ok=True)
source=OUT/'frozen-source';source.mkdir(exist_ok=True)
old=json.loads((BASE/'source-provenance.json').read_text())
assert old['source_fingerprint']=='99dc2ea2c4cae7ab5597f20c1654b482b55820269201723b3803f9f74c151da7'
assert sha(BASE/'opalx-source.tar.gz')==old['archives']['opalx-source.tar.gz']
with tarfile.open(BASE/'opalx-source.tar.gz')as t:t.extractall(source,filter='data')
overlay=json.loads((OUT/'changed-files.json').read_text())
for name,digest in overlay.items():
    assert sha(OUT/'before'/name)==sha(source/name),name
    assert sha(REPO/name)==digest,name
    shutil.copyfile(REPO/name,source/name)
manifest={line.split(maxsplit=1)[1]:line.split()[0]for line in (BASE/'source-files.sha256').read_text().splitlines()}
manifest={n:h for n,h in manifest.items()if not n.startswith('src/')}
files=sorted(p for p in source.rglob('*')if p.is_file())
manifest.update({'src/'+str(p.relative_to(source)):sha(p)for p in files})
with tarfile.open(stage/'opalx-source.tar.gz','w:gz')as t:
    for p in files:t.add(p,arcname=str(p.relative_to(source)),recursive=False)
text=''.join('%s  %s\n'%(h,n)for n,h in sorted(manifest.items()))
(stage/'source-files.sha256').write_text(text)
provenance=dict(old)
provenance.pop('timer_overlay_sha256',None)
provenance.update(parent_source_fingerprint=old['source_fingerprint'],source_fingerprint=hashlib.sha256(text.encode()).hexdigest(),
    source_files=len(manifest),description='Instrumented parent plus zero-field particle arithmetic and monitor-free pass skips; apertures/probes retained; performance run disables profiling.',
    task_changed_files=sorted(overlay),skip_overlay_sha256=overlay,local_test_matrix='35 PASS MPI launches including off/on1/2/4 and6 real tracker checks.',
    excludes_live_working_tree_edits=True)
provenance['archives']=dict(old['archives'],**{'opalx-source.tar.gz':sha(stage/'opalx-source.tar.gz')})
(stage/'source-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
for name in ['configure.sh','verify_dependencies.py','dependency-requirements.json','stage_remote.py','publish_build.py','run.sbatch']:
    (stage/name).write_text((BASE/name).read_text().replace(OLDROOT,ROOT))
p=stage/'stage_remote.py';p.write_text(p.read_text().replace("ROOT.parent/'hierarchy-opt-89288ced6-20261129'","ROOT.parent/'external-timers-89288ced6-20261130'"))
for name in ['local-test-results.json','local-test-results.csv','tracker-check-results.json','tracker-check-results.csv']:
    shutil.copyfile(OUT/name,stage/name)
assert json.loads((stage/'local-test-results.json').read_text())['status']=='PASS'
(stage/'analysis').mkdir(exist_ok=True)
for name in ['read_timing.py','validate_rf_smokes.py']:shutil.copyfile(BASE/'analysis'/name,stage/'analysis'/name)
build=(BASE/'build.sbatch').read_text().replace(OLDROOT,ROOT).replace('prab-fieldtimers-build','prab-fieldskips-build')
build=build.replace('TestDeviceExternalField TestMonitor TestFFT2D5Parallel)','TestDeviceExternalField TestMonitor TestPassiveRingProbe TestMarkOutsideAperture TestFFT2D5Parallel)')
build=build.replace('TestExternalFieldTiming|TestDeviceExternalField)', 'TestExternalFieldTiming|TestDeviceExternalField|TestPassiveRingProbe)')
build=build.replace('TestScalingFFAMagnet|TestMonitor)', 'TestScalingFFAMagnet|TestMonitor|TestMarkOutsideAperture)')
build=build.replace('targets=(TestExternalFieldTiming TestScalingFFAMagnet)','targets=(TestExternalFieldTiming TestScalingFFAMagnet TestMonitor TestPassiveRingProbe TestMarkOutsideAperture)')
build=build.replace('targets+=(TestDeviceExternalField TestMonitor)','targets+=(TestDeviceExternalField)')
(stage/'build.sbatch').write_text(build)
p=stage/'publish_build.py';p.write_text(p.read_text().replace('assert len(rows)==19','assert len(rows)==35'))
p=stage/'run.sbatch';run=p.read_text().replace('prab-fieldtimers-50','prab-fieldskips-50')
run=run.replace('export OPALX_PROFILE_EXTERNAL_FIELDS=1','unset OPALX_PROFILE_EXTERNAL_FIELDS')
run=run.replace('"$root/validate_profile.py"','"$root/validate_run.py"')
p.write_text(run)
shutil.copyfile(OUT/'validate_run.py',stage/'validate_run.py')
files=sorted(p for p in stage.rglob('*')if p.is_file()and p.name!='workflow.sha256')
(stage/'workflow.sha256').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(stage))for p in files))
with tarfile.open(OUT/'lumi-bundle.tar.gz','w:gz')as t:
    for p in sorted(stage.rglob('*')):
        if p.is_file():t.add(p,arcname=str(p.relative_to(stage)),recursive=False)
print(json.dumps(dict(root=ROOT,source_fingerprint=provenance['source_fingerprint'],bundle_sha256=sha(OUT/'lumi-bundle.tar.gz'))))
