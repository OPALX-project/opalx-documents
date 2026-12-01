#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,shutil,tarfile
REPO=Path('/Users/adelmann/git/opalx');OUT=Path(__file__).resolve().parent
BASE=REPO/'output/prab-field-skips-20261130/lumi'
OLDROOT='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130'
ROOT=OLDROOT.rsplit('/',1)[0]+'/enge-recurrence-89288ced6-20261130'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stage=OUT/'lumi';stage.mkdir(exist_ok=True);source=OUT/'frozen-source';source.mkdir(exist_ok=True)
old=json.loads((BASE/'source-provenance.json').read_text());assert old['source_fingerprint']=='3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764'
assert sha(BASE/'opalx-source.tar.gz')==old['archives']['opalx-source.tar.gz']
with tarfile.open(BASE/'opalx-source.tar.gz')as t:t.extractall(source,filter='data')
names=['src/AbsBeamline/EndFieldModel/Enge-inl.icc','src/AbsBeamline/EndFieldModel/Enge.h','unit_tests/AbsBeamline/EndFieldModel/TestEnge.cpp','unit_tests/AbsBeamline/EndFieldModel/EngeRecurrence.md']
for name in names:
 if (OUT/'before'/name).exists():assert sha(OUT/'before'/name)==sha(source/name),name
 else:assert not(source/name).exists(),name
 dest=source/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(REPO/name,dest)
 snap=OUT/'source-snapshot'/name;snap.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(REPO/name,snap)
overlay={n:sha(REPO/n)for n in names};(OUT/'changed-files.json').write_text(json.dumps(overlay,indent=2)+'\n')
manifest={line.split(maxsplit=1)[1]:line.split()[0]for line in(BASE/'source-files.sha256').read_text().splitlines()}
manifest={n:h for n,h in manifest.items()if not n.startswith('src/')}
files=sorted(p for p in source.rglob('*')if p.is_file());manifest.update({'src/'+str(p.relative_to(source)):sha(p)for p in files})
with tarfile.open(stage/'opalx-source.tar.gz','w:gz')as t:
 for p in files:t.add(p,arcname=str(p.relative_to(source)),recursive=False)
text=''.join('%s  %s\n'%(h,n)for n,h in sorted(manifest.items()));(stage/'source-files.sha256').write_text(text)
provenance=dict(old);provenance.pop('skip_overlay_sha256',None)
provenance.update(parent_source_fingerprint=old['source_fingerprint'],source_fingerprint=hashlib.sha256(text.encode()).hexdigest(),source_files=len(manifest),description='General arbitrary-polynomial Enge Taylor recurrence, all orders0..12, on tested field-skip source; no buffer/support changes.',task_changed_files=names,recurrence_overlay_sha256=overlay,local_test_matrix='47 PASS MPI launches on1/2/4,profiling off/on,Enge/Asymmetric/FFA/FFT2D5 integration.',excludes_live_working_tree_edits=True)
provenance['archives']=dict(old['archives'],**{'opalx-source.tar.gz':sha(stage/'opalx-source.tar.gz')});(stage/'source-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
for name in ['configure.sh','verify_dependencies.py','dependency-requirements.json','stage_remote.py','publish_build.py','run.sbatch']:
 (stage/name).write_text((BASE/name).read_text().replace(OLDROOT,ROOT))
p=stage/'stage_remote.py';p.write_text(p.read_text().replace("ROOT.parent/'external-timers-89288ced6-20261130'","ROOT.parent/'field-skips-89288ced6-20261130'"))
for name in ['local-test-results.json','local-test-results.csv']:shutil.copyfile(OUT/name,stage/name)
assert json.loads((stage/'local-test-results.json').read_text())['status']=='PASS'
(stage/'analysis').mkdir(exist_ok=True)
for name in ['read_timing.py','validate_rf_smokes.py']:shutil.copyfile(BASE/'analysis'/name,stage/'analysis'/name)
build=(BASE/'build.sbatch').read_text().replace(OLDROOT,ROOT).replace('prab-fieldskips-build','prab-enge-build').replace('--time=02:00:00','--time=00:45:00')
build=build.replace('targets=(opalx_exe ', 'targets=(opalx_exe TestEnge TestAsymmetricEnge ')
build=build.replace('targets=(TestExternalFieldTiming ', 'targets=(TestEnge TestAsymmetricEnge TestExternalFieldTiming ')
build=build.replace('      TestFFT2D5Parallel)', '      TestEnge|TestAsymmetricEnge) binary="$root/build/unit_tests/AbsBeamline/EndFieldModel/$target" ;;\n      TestFFT2D5Parallel)')
(stage/'build.sbatch').write_text(build)
p=stage/'publish_build.py';s=p.read_text().replace('assert len(rows)==35','assert len(rows)==47')
s=s.replace('rows.append(folder.name)', "ranks=int(re.search(r'-n([124])-',folder.name)[1])\n        summaries=re.findall(r'\\[=+\\]\\s+\\d+ tests? from .*? ran\\.',log)\n        assert len(summaries)==ranks,(folder,len(summaries),ranks)\n        rows.append(folder.name)")
p.write_text(s)
p=stage/'run.sbatch';s=p.read_text().replace('prab-fieldskips-50','prab-enge-profile-50').replace('--time=02:00:00','--time=00:45:00').replace('unset OPALX_PROFILE_EXTERNAL_FIELDS','export OPALX_PROFILE_EXTERNAL_FIELDS=1').replace('"$root/validate_run.py"','"$root/validate_profile.py"')
s=s.replace('date -u +%FT%TZ > COMPLETED','date -u +%FT%TZ > COMPLETED\nprintf \'OPALX_PROFILE_EXTERNAL_FIELDS=%s\\n\' "$OPALX_PROFILE_EXTERNAL_FIELDS" > profiling-environment.txt')
p.write_text(s)
s=(REPO/'output/prab-post-skip-profile-20261130/validate_profile.py').read_text()
s=s.replace('TASK=Path(__file__).resolve().parent\nROOT=TASK.parent\nBASE=ROOT',"ROOT=Path(__file__).resolve().parent\nBASE=ROOT.parent/'field-skips-89288ced6-20261130'")
s=s.replace('analysis/results/post-skip-profile-50-%s','analysis/results/enge-recurrence-50-%s')
s=s.replace("oldrun=BASE/'emittance-50/outputs/smok-24146147'", "oldrun=BASE/'emittance-50/outputs/smok-24147062'")
s=s.replace("BASE/'analysis/results/field-skips-50-24146147/skip-validation.json'", "BASE/'analysis/results/post-skip-profile-50-24147062/profile-validation.json'")
s=s.replace("assert old['binary_sha256']==request['binary_sha256'] and old['source_fingerprint']==request['source_fingerprint']", "assert old['profiling'] and old['source_fingerprint']=='3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764'")
s=s.replace('reference_job=24146147','reference_job=24147062').replace('clean_s_per_turn','baseline_profile_s_per_turn').replace('clean=a,profile=value','baseline=a,recurrence=value')
s=s.replace("'Completed-device profiling adds fences. Compare stage costs here; use unprofiled job24146147 for performance.'", "'Both runs enable completed-device profiling; ratios include fences and single-run/node variation, not unprofiled speedup.'")
s=s.replace('Same executable with profiling off/on; quantitative differences introduce no new numerical tolerance.', 'General recurrence changes floating-point evaluation order; quantitative beam differences introduce no new numerical tolerance.')
(stage/'validate_profile.py').write_text(s);shutil.copyfile(stage/'validate_profile.py',OUT/'validate_profile.py')
files=sorted(p for p in stage.rglob('*')if p.is_file()and p.name!='workflow.sha256')
(stage/'workflow.sha256').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(stage))for p in files))
with tarfile.open(OUT/'lumi-bundle.tar.gz','w:gz')as t:
 for p in sorted(stage.rglob('*')):
  if p.is_file():t.add(p,arcname=str(p.relative_to(stage)),recursive=False)
print(json.dumps(dict(root=ROOT,source_fingerprint=provenance['source_fingerprint'],bundle_sha256=sha(OUT/'lumi-bundle.tar.gz'))))
