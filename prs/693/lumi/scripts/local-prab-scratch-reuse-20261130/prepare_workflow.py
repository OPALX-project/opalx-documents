#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,shutil,tarfile
REPO=Path('/Users/adelmann/git/opalx');OUT=Path(__file__).resolve().parent
BASE=REPO/'output/prab-enge-recurrence-20261130/lumi'
OLDROOT='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-recurrence-89288ced6-20261130'
ROOT=OLDROOT.rsplit('/',1)[0]+'/scratch-reuse-89288ced6-20261130'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stage=OUT/'lumi';stage.mkdir(exist_ok=True);source=OUT/'frozen-source';source.mkdir(exist_ok=True)
old=json.loads((BASE/'source-provenance.json').read_text());assert old['source_fingerprint']=='cc5a69f8fb3268a165d94a1c954765cb258bd076424dad8974bd6d5553e11303'
assert sha(BASE/'opalx-source.tar.gz')==old['archives']['opalx-source.tar.gz']
with tarfile.open(BASE/'opalx-source.tar.gz')as t:t.extractall(source,filter='data')
names=['src/Utilities/CMakeLists.txt','src/Utilities/ExternalFieldScratch.h','src/Utilities/ExternalFieldScratch.cpp','src/PartBunch/ParticleContainer.hpp','src/AbsBeamline/ScalingFFAMagnet.cpp','src/AbsBeamline/ScalingFFAMagnet.h','unit_tests/AbsBeamline/TestScalingFFAMagnet.cpp','unit_tests/AbsBeamline/FieldScratchReuse.md','unit_tests/Algorithms/ExternalFieldProfiling.md']
for name in names:
 if (OUT/'before'/name).exists():assert sha(OUT/'before'/name)==sha(source/name),name
 else:assert not(source/name).exists(),name
 dest=source/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(REPO/name,dest)
 snap=OUT/'source-snapshot'/name;snap.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(REPO/name,snap)
overlay={n:sha(REPO/n)for n in names};(OUT/'changed-files.json').write_text(json.dumps(overlay,indent=2)+'\n')
manifest={line.split(maxsplit=1)[1]:line.split()[0]for line in(BASE/'source-files.sha256').read_text().splitlines()};manifest={n:h for n,h in manifest.items()if not n.startswith('src/')}
files=sorted(p for p in source.rglob('*')if p.is_file());manifest.update({'src/'+str(p.relative_to(source)):sha(p)for p in files})
with tarfile.open(stage/'opalx-source.tar.gz','w:gz')as t:
 for p in files:t.add(p,arcname=str(p.relative_to(source)),recursive=False)
text=''.join('%s  %s\n'%(h,n)for n,h in sorted(manifest.items()));(stage/'source-files.sha256').write_text(text)
provenance=dict(old);provenance.pop('recurrence_overlay_sha256',None)
provenance.update(parent_source_fingerprint=old['source_fingerprint'],source_fingerprint=hashlib.sha256(text.encode()).hexdigest(),source_files=len(manifest),description='Per-container general high-water field scratch reuse; exact active views, asynchronous derivative reset, fenced growth/lifetime, no field/support changes.',task_changed_files=names,scratch_overlay_sha256=overlay,local_test_matrix='59 PASS MPI launches on1/2/4 with particle-container and field/model/FFT tests,profiling off/on.',excludes_live_working_tree_edits=True)
provenance['archives']=dict(old['archives'],**{'opalx-source.tar.gz':sha(stage/'opalx-source.tar.gz')});(stage/'source-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
for name in ['configure.sh','verify_dependencies.py','dependency-requirements.json','stage_remote.py','publish_build.py','run.sbatch','build.sbatch']:
 (stage/name).write_text((BASE/name).read_text().replace(OLDROOT,ROOT))
p=stage/'stage_remote.py';p.write_text(p.read_text().replace("ROOT.parent/'field-skips-89288ced6-20261130'","ROOT.parent/'enge-recurrence-89288ced6-20261130'"))
for name in ['local-test-results.json','local-test-results.csv']:shutil.copyfile(OUT/name,stage/name)
assert json.loads((stage/'local-test-results.json').read_text())['status']=='PASS'
(stage/'analysis').mkdir(exist_ok=True)
for name in ['read_timing.py','validate_rf_smokes.py']:shutil.copyfile(BASE/'analysis'/name,stage/'analysis'/name)
p=stage/'build.sbatch';s=p.read_text().replace('prab-enge-build','prab-scratch-build')
s=s.replace('targets=(opalx_exe ', 'targets=(opalx_exe TestMultiContainerPartBunch TestParticleContainer ')
s=s.replace('targets=(TestEnge ', 'targets=(TestMultiContainerPartBunch TestParticleContainer TestEnge ')
s=s.replace('      TestFFT2D5Parallel)', '      TestMultiContainerPartBunch|TestParticleContainer) binary="$root/build/unit_tests/PartBunch/$target" ;;\n      TestFFT2D5Parallel)')
p.write_text(s)
p=stage/'publish_build.py';p.write_text(p.read_text().replace('assert len(rows)==47','assert len(rows)==59'))
p=stage/'run.sbatch';p.write_text(p.read_text().replace('prab-enge-profile-50','prab-scratch-profile-50'))
s=(BASE/'validate_profile.py').read_text().replace("BASE=ROOT.parent/'field-skips-89288ced6-20261130'", "BASE=ROOT.parent/'enge-recurrence-89288ced6-20261130'")
s=s.replace('analysis/results/enge-recurrence-50-%s','analysis/results/scratch-reuse-50-%s')
s=s.replace("oldrun=BASE/'emittance-50/outputs/smok-24147062'", "oldrun=BASE/'emittance-50/outputs/smok-24147655'")
s=s.replace("BASE/'analysis/results/post-skip-profile-50-24147062/profile-validation.json'", "BASE/'analysis/results/enge-recurrence-50-24147655/profile-validation.json'")
s=s.replace('3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764',old['source_fingerprint'])
s=s.replace('reference_job=24147062','reference_job=24147655').replace('recurrence=value','reuse=value')
s=s.replace('General recurrence changes floating-point evaluation order; quantitative beam differences introduce no new numerical tolerance.', 'Scratch lifetime/synchronization changes; quantitative beam differences introduce no new numerical tolerance.')
(stage/'validate_profile.py').write_text(s);shutil.copyfile(stage/'validate_profile.py',OUT/'validate_profile.py')
files=sorted(p for p in stage.rglob('*')if p.is_file()and p.name!='workflow.sha256')
(stage/'workflow.sha256').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(stage))for p in files))
with tarfile.open(OUT/'lumi-bundle.tar.gz','w:gz')as t:
 for p in sorted(stage.rglob('*')):
  if p.is_file():t.add(p,arcname=str(p.relative_to(stage)),recursive=False)
print(json.dumps(dict(root=ROOT,source_fingerprint=provenance['source_fingerprint'],bundle_sha256=sha(OUT/'lumi-bundle.tar.gz'))))
