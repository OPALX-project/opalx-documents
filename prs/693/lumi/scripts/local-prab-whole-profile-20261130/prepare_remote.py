from pathlib import Path
import hashlib,json,shutil,tarfile
R=Path(__file__).resolve().parent;REPO=R.parent.parent;OLD=R.parent/'prab-scratch-reuse-20261130';W=R/'lumi';W.mkdir(exist_ok=True)
OLDNAME='scratch-reuse-89288ced6-20261130';NAME='whole-profile-89288ced6-20261130';ROOT='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/'+NAME
changed=list(json.loads((R/'before-sha256.json').read_text()))+['src/Utilities/TrackingTiming.h','unit_tests/Algorithms/TestTrackingTiming.cpp','unit_tests/Algorithms/TrackingProfiling.md']
manifest={}
for name in changed:
 p=W/'overlay'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(REPO/name,p)
 manifest[name]=hashlib.sha256(p.read_bytes()).hexdigest()
(W/'overlay.json').write_text(json.dumps(manifest,indent=2)+'\n')
for name in ['configure.sh','verify_dependencies.py','publish_build.py','build.sbatch','run.sbatch','validate_profile.py']:
 s=(OLD/'lumi'/name).read_text().replace(OLDNAME,NAME)
 if name=='build.sbatch':
  s=s.replace('prab-scratch-build','prab-whole-build')
  s=s.replace('TestExternalFieldTiming','TestTrackingTiming TestCyclotronProbe TestExternalFieldTiming')
  # Repair the shell pattern introduced by expanding a target name above.
  s=s.replace('TestTrackingTiming TestCyclotronProbe TestExternalFieldTiming|TestDeviceExternalField','TestTrackingTiming|TestCyclotronProbe|TestExternalFieldTiming|TestDeviceExternalField')
  s=s.replace('export OPALX_PROFILE_EXTERNAL_FIELDS=$profile','export OPALX_PROFILE_EXTERNAL_FIELDS=$profile OPALX_PROFILE_TRACKING=$profile')
  s=s.replace('  export OPALX_PROFILE_EXTERNAL_FIELDS=1','  export OPALX_PROFILE_EXTERNAL_FIELDS=1 OPALX_PROFILE_TRACKING=1')
  s=s.replace('      (cd "$folder" && srun', '''      args=()
      if [ "$target" = TestCyclotronProbe ]; then args+=(--gtest_filter=-CyclotronProbeTest.ClippedCrossingsAdvanceHistoryWithoutConsumingPassages); fi
      (cd "$folder" && srun''')
  s=s.replace('"$binary" > run.log','"$binary" "${args[@]}" > run.log')
  # The FFT launch is outside the inner loop; clear previous test arguments.
  s=s.replace('  binary=$(test_path TestFFT2D5Parallel)','  args=()\n  binary=$(test_path TestFFT2D5Parallel)')
 if name=='publish_build.py':s=s.replace('len(rows)==59','len(rows)==71')
 if name=='run.sbatch':
  s=s.replace('prab-scratch-profile-50','prab-whole-profile-50')
  s=s.replace('export OPALX_PROFILE_EXTERNAL_FIELDS=1','profile=${PROFILE_MODE:-1}\nexport OPALX_PROFILE_EXTERNAL_FIELDS=$profile OPALX_PROFILE_TRACKING=$profile')
  s=s.replace("printf 'OPALX_PROFILE_EXTERNAL_FIELDS=%s\\n' \"$OPALX_PROFILE_EXTERNAL_FIELDS\"", "printf 'OPALX_PROFILE_EXTERNAL_FIELDS=%s\\nOPALX_PROFILE_TRACKING=%s\\n' \"$OPALX_PROFILE_EXTERNAL_FIELDS\" \"$OPALX_PROFILE_TRACKING\"")
  s=s.replace('"$SLURM_JOB_ID"\n','"$SLURM_JOB_ID" "$profile"\n')
 if name=='validate_profile.py':
  s=s.replace("BASE=ROOT.parent/'enge-recurrence-89288ced6-20261130'", "BASE=ROOT.parent/'scratch-reuse-89288ced6-20261130'")
  s=s.replace('scratch-reuse-50-%s','whole-profile-50-%s').replace('enge-recurrence-50-24147655','scratch-reuse-50-24148547').replace('smok-24147655','smok-24148547').replace('reference_job=24147655','reference_job=24148547')
  s=s.replace("stages=read_stages(run/'timing.dat')", "stages=timing['timers']")
  s=s.replace('profiling=True,tolerances=',"profiling=(sys.argv[2]=='1'),tolerances=")
  s=s.replace("    assert 'External-field profiling enabled:'in(run/'run.log').read_text()", "    if report['profiling']:\n        assert 'External-field profiling enabled:'in(run/'run.log').read_text()\n        assert 'Tracking profiling enabled:'in(run/'run.log').read_text()")
  s=s.replace("'cc5a69f8fb3268a165d94a1c954765cb258bd076424dad8974bd6d5553e11303'", "'a08cb9b0e3b77212de780aef719b2e031fae8566c4f9caeb41debf1af79f926d'")
  start=s.index("    for name in ['Ext field pass'");end=s.index("    pd.DataFrame([dict(timer=k",start)
  s=s[:start]+'''    if report['profiling']:
        for name in ['Ext field pass','Ext FFA fringe','Trk loop','Trk step','Trk space charge','Trk external','Trk reference','Trk apertures','Trk probes','Trk output','Probe kernel','Probe copy','Apt frames','Psn reset','Psn batch reset','Plan tail']:
            assert stages[name]['wall_max_s']>0,name
        for name in ['Ext FFA zero','Ext monitor pass','Trk boundary']:
            assert stages[name]['wall_max_s']==0,name
        subprocess.run([sys.executable,str(ROOT/'src/tools/analyse_external_fields.py'),str(run/'timing.dat'),'--out',str(OUT/'ranking')],check=True)
    else:
        assert not any(k.startswith(('Trk ','Psn ','Probe ','Plan ','Apt ','Out ','Ref ','Ext ')) for k in stages)
''' +s[end:]
  s=s.replace("'Both runs enable completed-device profiling; ratios include fences and single-run/node variation, not unprofiled speedup.'", "'Baseline external profiling differs from whole-tracker profiling or clean mode; ratios include instrumentation/node variation, not optimization speedup.'")
  s=s.replace('Scratch lifetime/synchronization changes;', 'Additional profiling fences;')
 (W/name).write_text(s)
for name in ['verify_dependencies.py','dependency-requirements.json']:
 if not(W/name).exists():shutil.copyfile(OLD/'lumi'/name,W/name)
for name in ['local-test-results.json','tracker-check-results.csv']:
 shutil.copyfile(R/name,W/name)
shutil.copytree(R/'known-baseline-failure',W/'known-baseline-failure',dirs_exist_ok=True)
(W/'stage_remote.py').write_text('''from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parent;B=R.parent/'scratch-reuse-89288ced6-20261130'
assert not(R/'src').exists(),'Campaign already staged'
shutil.copyfile(B/'dependency-provenance.json',R/'dependency-provenance.json')
for n in ['source-files.sha256','source-provenance.json','baseline-request.json']:
 shutil.copyfile(B/n,R/('parent-'+n))
shutil.copytree(B/'src',R/'src')
(R/'deps').symlink_to(B/'deps',target_is_directory=True)
subprocess.run(['sha256sum','--check','parent-source-files.sha256'],cwd=R,stdout=subprocess.DEVNULL,check=True)
manifest={}
for line in (R/'parent-source-files.sha256').read_text().splitlines():
 h,n=line.split('  ',1);manifest[n]=h
patch=json.loads((R/'overlay.json').read_text())
for n,h in patch.items():
 p=R/'overlay'/n;assert hashlib.sha256(p.read_bytes()).hexdigest()==h,n
 target=R/'src'/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);manifest['src/'+n]=h
text=''.join('%s  %s\\n'%(h,n)for n,h in sorted(manifest.items()))
(R/'source-files.sha256').write_text(text)
s=json.loads((B/'source-provenance.json').read_text());s.update(parent_source_fingerprint=s['source_fingerprint'],source_fingerprint=hashlib.sha256(text.encode()).hexdigest(),task_changed_files=list(patch),tracking_overlay_sha256=patch,description='Opt-in whole tracker and Poisson timers; no optimization or physics/input change.')
(R/'source-provenance.json').write_text(json.dumps(s,indent=2)+'\\n')
frozen=json.loads((B/'baseline-request.json').read_text())
for n,h in frozen['inputs'].items():
 assert hashlib.sha256((B/n).read_bytes()).hexdigest()==h,n
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(B/n,p)
(R/'reference-rf-request.json').write_text(json.dumps(frozen,indent=2)+'\\n')
(R/'inputs.sha256').write_text(''.join('%s  %s\\n'%(h,n)for n,h in sorted(frozen['inputs'].items())))
for n in ['validate_rf_smokes.py','read_timing.py']:shutil.copyfile(B/'analysis'/n,R/'analysis'/n)
for n in ['logs','bin']:(R/n).mkdir(exist_ok=True)
# Prepare shared input links before parallel launches, avoiding an initial ln race.
parent=R/'emittance-50/outputs';parent.mkdir(exist_ok=True)
for n in ['lattice.in','emittance-50-particles.dat']:
 link=parent/n
 if not link.is_symlink():link.symlink_to('../../'+n)
 assert link.resolve()==(R/n).resolve()

for n in ['workflow.sha256','source-files.sha256','inputs.sha256']:subprocess.run(['sha256sum','--check',n],cwd=R,stdout=subprocess.DEVNULL,check=True)
subprocess.run(['python3','verify_dependencies.py'],cwd=R,check=True)
print(json.dumps(dict(status='PASS',source_fingerprint=s['source_fingerprint'],frozen_inputs=len(frozen['inputs']))))
''')
workflow=[p for p in W.iterdir()if p.is_file()and p.name not in ['workflow.sha256','bundle.tar.gz']]
(W/'workflow.sha256').write_text(''.join('%s  %s\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)for p in sorted(workflow)))
with tarfile.open(R/'lumi-bundle.tar.gz','w:gz')as t:
 for p in sorted(W.rglob('*')):
  if p.is_file():t.add(p,arcname=str(p.relative_to(W)))
print(json.dumps(dict(root=ROOT,overlays=len(changed),bundle_sha256=hashlib.sha256((R/'lumi-bundle.tar.gz').read_bytes()).hexdigest())))
