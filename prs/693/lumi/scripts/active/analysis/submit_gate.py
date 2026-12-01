from pathlib import Path
import json
import subprocess
import hashlib

base = Path('/flash/project_465002453/2d5-PRAB-PAPER')
path = base / 'analysis/rf-smoke-request-20261127.json'
request = json.loads(path.read_text())
assert 'validation_job' not in request, 'validation already submitted'
assert len(request['smokes']) == 3 and not request['production']
request['workflow_sha256'] = {
    name: hashlib.sha256((base / 'analysis' / name).read_bytes()).hexdigest()
    for name in ['run_rf.sbatch', 'validate_rf_smokes.py', 'validate_rf.sbatch']}
# Persist the code identities before the dependent job could begin.
path.write_text(json.dumps(request, indent=2) + '\n')
dependency = 'afterok:' + ':'.join(str(j['job']) for j in request['smokes'])
job = subprocess.check_output([
    'sbatch', '--parsable', '--dependency=' + dependency,
    '--chdir=' + str(base / 'analysis'),
    '--output=' + str(base / 'analysis/rf-gate-%j.log'),
    str(base / 'analysis/validate_rf.sbatch')], universal_newlines=True).strip().split(';')[0]
request['validation_job'] = job
request['validation_dependency'] = dependency
path.write_text(json.dumps(request, indent=2) + '\n')
print('Validation gate job', job, dependency, flush=True)
