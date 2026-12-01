from pathlib import Path
import datetime,json,hashlib,subprocess
b=Path('/flash/project_465002453/2d5-PRAB-PAPER');a=b/'analysis';p=a/'rf-production-analysis-request-20261127.json'
assert not p.exists(), 'analysis request already exists; inspect before retry'
r=json.loads((a/'rf-smoke-request-20261127.json').read_text())
for run in r['production']:
 assert (b/('emittance-%s/outputs/prod-%s/COMPLETED'%(run['emittance'],run['job']))).exists()
d=dict(UTC=datetime.datetime.utcnow().isoformat()+'Z',production=r['production'],job=None,
 script_sha256=hashlib.sha256((a/'analyze_rf_production.py').read_bytes()).hexdigest())
p.write_text(json.dumps(d,indent=2)+'\n')
job=subprocess.check_output(['sbatch','--parsable','--chdir='+str(a),
 '--output='+str(a/'rf-production-analysis-%j.log'),str(a/'analyze_rf_production.sbatch')],
 universal_newlines=True).strip().split(';')[0]
d['job']=job;p.write_text(json.dumps(d,indent=2)+'\n');print('Analysis job',job,flush=True)
