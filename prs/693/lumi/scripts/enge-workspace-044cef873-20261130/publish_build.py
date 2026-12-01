from pathlib import Path
import json,hashlib,shutil,re,os
R=Path(__file__).resolve().parent;rows=[]
assert json.loads((R/'local-test-results.json').read_text())['status']=='PASS'
for f in sorted((R/'build-validation').iterdir()):
 s=(f/'run.log').read_text();n=int(re.search(r'-n([124])$',f.name)[1]);counts=re.findall(r'\[=+\]\s+(\d+) tests? from .*? ran\.',s)
 assert len(counts)==n and '[  PASSED  ]'in s and not re.search(r'\[\s*FAILED\s*\]',s),str(f)
 rows.append(dict(test=f.name,ranks=n,tests_per_rank=max(map(int,counts))))
assert len(rows)==13
binary=next(p for p in [R/'build/bin/opalx',R/'build/src/opalx']if p.is_file());dest=R/'bin/candidate';shutil.copy2(binary,dest);dest.chmod(0o750)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
q=json.loads((R/'request.json').read_text());q['binaries']['candidate']=sha(dest);(R/'request.json').write_text(json.dumps(q,indent=2)+'\n')
report=dict(status='PASS',job=os.environ['SLURM_JOB_ID'],tests=rows,binary_sha256=sha(dest),source_fingerprint=json.loads((R/'source-provenance.json').read_text())['source_fingerprint'])
(R/'build-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
