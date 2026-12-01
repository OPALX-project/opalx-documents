#!/usr/bin/env python3
from pathlib import Path
import json,subprocess,sys,traceback,datetime,hashlib
R=Path(__file__).resolve().parent;p=R/'pipeline-state.json'
s=json.loads(p.read_text())
def save():
 s['updated_UTC']=datetime.datetime.now(datetime.timezone.utc).isoformat();q=p.with_suffix('.tmp');q.write_text(json.dumps(s,indent=2)+'\n');q.replace(p)
try:
 assert hashlib.sha256((R/'bin/opalx').read_bytes()).hexdigest()==s['binary_sha256']
 s['status']='PRODUCTION_VALIDATION';save()
 ids=[s['production'][str(e)]for e in [50,70,90]]
 subprocess.run([sys.executable,str(R/'validate_outputs.py'),'prod',*ids],cwd=R,check=True)
 assert json.loads((R/'baseline-results.json').read_text())['status']=='PASS'
 s['production_validation']='PASS';s['status']='NAFF_RUNNING';save()
 subprocess.run([sys.executable,str(R/'analyze_full_production.py')],cwd=R,check=True)
 report=json.loads((R/'analysis/results/naff-comparison/comparison-summary.json').read_text());assert report['status']=='PASS'
 s['status']='COMPLETE';s['comparison']=report['comparison'];save()
except Exception:
 s['status']='FAILED';s['traceback']=traceback.format_exc();save();raise
print(json.dumps(s),flush=True)
