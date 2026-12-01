from pathlib import Path
import datetime, hashlib, json, shutil, subprocess

base = Path('/flash/project_465002453/2d5-PRAB-PAPER')
a = base / 'analysis'
p = a / 'rf-smoke-request-20261127.json'
r = json.loads(p.read_text())
old = r['validation_job']
assert not r['production']
out = a / 'results/rf-60kv-smokes-20261127'
assert not (out / 'PRODUCTION_SUBMISSION_STARTED').exists()
state = subprocess.check_output(['sacct','-X','-n','-j',old,'--format=State','-P'],
                                universal_newlines=True).strip().split('|')[0]
assert state == 'FAILED', state
failed = json.loads((out / 'diagnostics.json').read_text())
assert failed['status'] == 'FAIL'
shutil.copyfile(str(out / 'diagnostics.json'), str(out / ('diagnostics-attempt-%s.json' % old)))
r.setdefault('validation_attempts', []).append(dict(job=old,status='FAILED',
    reason='Path-string comparison rejected equivalent /flash and /pfs/lustref1/flash aliases; binary SHA matched.'))
r.setdefault('workflow_revision_history', []).append(dict(previous_sha256=r['workflow_sha256'],
    UTC=datetime.datetime.utcnow().isoformat()+'Z',
    reason='Resolve both executable paths before comparison; preserve binary SHA and all physics tolerances. Include traceback on failures.'))
r['workflow_sha256'] = {name:hashlib.sha256((a / name).read_bytes()).hexdigest()
                        for name in r['workflow_sha256']}
p.write_text(json.dumps(r,indent=2)+'\n')
for smoke in r['smokes']:
    assert (base / ('emittance-%s/outputs/smok-%s/COMPLETED' % (smoke['emittance'],smoke['job']))).exists()
job = subprocess.check_output(['sbatch','--parsable','--chdir='+str(a),
    '--output='+str(a/'rf-gate-%j.log'),str(a/'validate_rf.sbatch')],
    universal_newlines=True).strip().split(';')[0]
r['validation_job']=job
r['validation_dependency']='Three already-completed smokes; full physics gate repeated'
p.write_text(json.dumps(r,indent=2)+'\n')
print('Retry validation gate',job,flush=True)
