from pathlib import Path
import json, hashlib, subprocess, datetime

base = Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis')
path = base / 'rf-smoke-request-20261127.json'
request = json.loads(path.read_text())
state = subprocess.check_output(['squeue', '-h', '-j', request['validation_job'], '-o', '%T %r'],
                                universal_newlines=True).strip()
assert state == 'PENDING Dependency', state
assert not request['production']
request.setdefault('workflow_revision_history', []).append(dict(
    previous_sha256=request['workflow_sha256'], UTC=datetime.datetime.utcnow().isoformat()+'Z',
    reason='Require resolved RF voltage estimate: standard error below1kV. Gate tightened before RF0 results; no run input changes.'))
request['workflow_sha256'] = {name: hashlib.sha256((base / name).read_bytes()).hexdigest()
                            for name in request['workflow_sha256']}
path.write_text(json.dumps(request, indent=2)+'\n')
print('Updated workflow identities while gate waits for smoke dependencies', flush=True)
