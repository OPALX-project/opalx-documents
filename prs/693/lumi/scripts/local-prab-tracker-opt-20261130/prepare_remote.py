from pathlib import Path
import json,hashlib,shutil,tarfile,difflib
R=Path(__file__).resolve().parent;REPO=R.parent.parent;B=R.parent/'prab-whole-profile-20261130';W=R/'lumi';W.mkdir(exist_ok=True)
OLD='whole-profile-89288ced6-20261130';NEW='tracker-opt-89288ced6-20261130'
before=json.loads((R/'before-sha256.json').read_text())
changed=[n for n,h in before.items()if hashlib.sha256((REPO/n).read_bytes()).hexdigest()!=h]+['unit_tests/SpaceCharge/TestFFT2D5PlanCache.cpp','unit_tests/Algorithms/ApertureAndFFTCacheOptimization.md']
parent={n:h for h,n in [line.split('  ',1)for line in (B/'evidence/source-files.sha256').read_text().splitlines()]}
for n,h in before.items():assert parent['src/'+n]==h,n
manifest={};patch=[]
for n in changed:
 p=W/'overlay'/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(REPO/n,p);manifest[n]=hashlib.sha256(p.read_bytes()).hexdigest()
 old=(R/'before'/n).read_text().splitlines(True)if(R/'before'/n).exists()else[]
 patch+=difflib.unified_diff(old,(REPO/n).read_text().splitlines(True),fromfile='a/'+n,tofile='b/'+n)
(R/'task.patch').write_text(''.join(patch));(R/'changed-files.json').write_text(json.dumps(changed,indent=2)+'\n')
(W/'overlay.json').write_text(json.dumps(manifest,indent=2)+'\n');shutil.copyfile(R/'before-sha256.json',W/'before-sha256.json')
for n in ['configure.sh','build.sbatch','run.sbatch','verify_dependencies.py','dependency-requirements.json','publish_build.py','validate_profile.py']:
 s=(B/'lumi'/n).read_text().replace(OLD,NEW)
 if n=='build.sbatch':
  s=s.replace('prab-whole-build','prab-tracker-opt-build')
  s=s.replace('TestTrackingTiming','TestFFT2D5PlanCache TestTrackingTiming')
  s=s.replace('TestFFT2D5PlanCache TestTrackingTiming|TestCyclotronProbe','TestTrackingTiming|TestCyclotronProbe')
  s=s.replace('TestFFT2D5Parallel) binary=', 'TestFFT2D5PlanCache|TestFFT2D5Numerics|TestFFT2D5Parallel) binary=')
  s=s.replace('targets=(opalx_exe ', 'targets=(opalx_exe TestFFT2D5Numerics ')
  s=s.replace('then targets+=(TestDeviceExternalField);', 'then targets+=(TestDeviceExternalField TestFFT2D5Numerics);')
 if n=='publish_build.py':s=s.replace('len(rows)==71','len(rows)==79')
 if n=='run.sbatch':s=s.replace('prab-whole-profile-50','prab-tracker-opt-50')
 if n=='validate_profile.py':
  s=s.replace("BASE=ROOT.parent/'scratch-reuse-89288ced6-20261130'", "BASE=ROOT.parent/'whole-profile-89288ced6-20261130'")
  s=s.replace('whole-profile-50-%s','tracker-opt-50-%s')
  s=s.replace("oldrun=BASE/'emittance-50/outputs/smok-24148547'", "refjob=24150282 if report['profiling'] else 24150636;oldrun=BASE/('emittance-50/outputs/smok-%s'%refjob)")
  s=s.replace("old=json.loads((BASE/'analysis/results/scratch-reuse-50-24148547/profile-validation.json').read_text())", "old=json.loads((BASE/('analysis/results/whole-profile-50-%s/profile-validation.json'%refjob)).read_text())")
  s=s.replace("assert old['profiling'] and old['source_fingerprint']=='a08cb9b0e3b77212de780aef719b2e031fae8566c4f9caeb41debf1af79f926d'", "assert old['profiling']==report['profiling'] and old['source_fingerprint']=='3a7710b4161d0b42cd038a554eae33d270ccbd36a15ccfadb913c90f07545073'")
  s=s.replace(",'Apt frames','Psn reset','Psn batch reset'", ",'Apt mark','Psn batch reset'")
  s=s.replace("'Ext monitor pass','Trk boundary'", "'Ext monitor pass','Trk boundary','Apt frames','Psn reset'")
  s=s.replace('reference_job=24148547','reference_job=refjob')
  s=s.replace("'Baseline external profiling differs from whole-tracker profiling or clean mode; ratios include instrumentation/node variation, not optimization speedup.'", "'Matched profiling modes and unchanged inputs; single short runs on different nodes do not establish uncertainty.'")
  s=s.replace("'Additional profiling fences; quantitative beam differences introduce no new numerical tolerance.'", "'Aperture round trips removed; quantitative beam differences are reported with existing engineering gates unchanged.'")
 (W/n).write_text(s)
for n in ['local-test-results.json','tracker-check-results.csv']:shutil.copyfile(R/n,W/n)
shutil.copytree(B/'known-baseline-failure',W/'known-baseline-failure',dirs_exist_ok=True)
s=(B/'lumi/stage_remote.py').read_text().replace("B=R.parent/'scratch-reuse-89288ced6-20261130'", "B=R.parent/'whole-profile-89288ced6-20261130'")
s=s.replace("patch=json.loads((R/'overlay.json').read_text())", "for n,h in json.loads((R/'before-sha256.json').read_text()).items():\n assert hashlib.sha256((B/'src'/n).read_bytes()).hexdigest()==h,n\npatch=json.loads((R/'overlay.json').read_text())")
s=s.replace("description='Opt-in whole tracker and Poisson timers; no optimization or physics/input change.'", "description='General register-local apertures, single batch-owned field reset and bounded LRU row-plan cache; unchanged inputs/predicates/FFT sizes.'")
s=s.replace("(R/'source-provenance.json').write_text", "s['source_files']=len(manifest)\ns['parent_archives']=s.pop('archives',s.get('parent_archives',{}))\ns['optimization_overlay_sha256']=s.pop('tracking_overlay_sha256')\n(R/'source-provenance.json').write_text")
needle="for n in ['logs','bin']:(R/n).mkdir(exist_ok=True)";assert needle in s
s=s.replace(needle,needle+"\nparent=R/'emittance-50/outputs';parent.mkdir(exist_ok=True)\nfor n in ['lattice.in','emittance-50-particles.dat']:\n link=parent/n\n if not link.is_symlink():link.symlink_to('../../'+n)\n assert link.resolve()==(R/n).resolve()")
(W/'stage_remote.py').write_text(s)
files=[p for p in W.iterdir()if p.is_file()and p.name not in ['workflow.sha256']]
(W/'workflow.sha256').write_text(''.join('%s  %s\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)for p in sorted(files)))
with tarfile.open(R/'lumi-bundle.tar.gz','w:gz')as t:
 for p in sorted(W.rglob('*')):
  if p.is_file()and'__pycache__'not in p.parts:t.add(p,arcname=str(p.relative_to(W)))
print(json.dumps(dict(root='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/'+NEW,changed_files=len(changed),bundle_sha256=hashlib.sha256((R/'lumi-bundle.tar.gz').read_bytes()).hexdigest())))
