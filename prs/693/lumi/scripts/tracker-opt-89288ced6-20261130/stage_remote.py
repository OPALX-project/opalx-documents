from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parent;B=R.parent/'whole-profile-89288ced6-20261130'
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
for n,h in json.loads((R/'before-sha256.json').read_text()).items():
 assert hashlib.sha256((B/'src'/n).read_bytes()).hexdigest()==h,n
patch=json.loads((R/'overlay.json').read_text())
for n,h in patch.items():
 p=R/'overlay'/n;assert hashlib.sha256(p.read_bytes()).hexdigest()==h,n
 target=R/'src'/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target);manifest['src/'+n]=h
text=''.join('%s  %s\n'%(h,n)for n,h in sorted(manifest.items()))
(R/'source-files.sha256').write_text(text)
s=json.loads((B/'source-provenance.json').read_text());s.update(parent_source_fingerprint=s['source_fingerprint'],source_fingerprint=hashlib.sha256(text.encode()).hexdigest(),task_changed_files=list(patch),tracking_overlay_sha256=patch,description='General register-local apertures, single batch-owned field reset and bounded LRU row-plan cache; unchanged inputs/predicates/FFT sizes.')
s['source_files']=len(manifest)
s['parent_archives']=s.pop('archives',s.get('parent_archives',{}))
s['optimization_overlay_sha256']=s.pop('tracking_overlay_sha256')
(R/'source-provenance.json').write_text(json.dumps(s,indent=2)+'\n')
frozen=json.loads((B/'baseline-request.json').read_text())
for n,h in frozen['inputs'].items():
 assert hashlib.sha256((B/n).read_bytes()).hexdigest()==h,n
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(B/n,p)
(R/'reference-rf-request.json').write_text(json.dumps(frozen,indent=2)+'\n')
(R/'inputs.sha256').write_text(''.join('%s  %s\n'%(h,n)for n,h in sorted(frozen['inputs'].items())))
for n in ['validate_rf_smokes.py','read_timing.py']:shutil.copyfile(B/'analysis'/n,R/'analysis'/n)
for n in ['logs','bin']:(R/n).mkdir(exist_ok=True)
parent=R/'emittance-50/outputs';parent.mkdir(exist_ok=True)
for n in ['lattice.in','emittance-50-particles.dat']:
 link=parent/n
 if not link.is_symlink():link.symlink_to('../../'+n)
 assert link.resolve()==(R/n).resolve()
for n in ['workflow.sha256','source-files.sha256','inputs.sha256']:subprocess.run(['sha256sum','--check',n],cwd=R,stdout=subprocess.DEVNULL,check=True)
subprocess.run(['python3','verify_dependencies.py'],cwd=R,check=True)
print(json.dumps(dict(status='PASS',source_fingerprint=s['source_fingerprint'],frozen_inputs=len(frozen['inputs']))))
