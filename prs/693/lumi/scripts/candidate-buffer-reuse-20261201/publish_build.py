from pathlib import Path
import hashlib,json,re,os,shutil
R=Path(__file__).resolve().parent;rows=[]
for f in sorted((R/'build-validation').iterdir()):
 text=(f/'run.log').read_text();n=int(re.search(r'-n([124])$',f.name)[1]);counts=re.findall(r'\[=+\]\s+(\d+) tests? from .*? ran\.',text)
 assert len(counts)==n and '[  PASSED  ]' in text and not re.search(r'\[\s*FAILED\s*\]',text),str(f)
 rows.append(dict(test=f.name,ranks=n,tests_per_rank=max(map(int,counts))))
assert len(rows)==23
p=next(p for p in [R/'build/bin/opalx',R/'build/src/opalx']if p.is_file());d=R/'bin/candidate';shutil.copy2(p,d);d.chmod(0o750)
h=hashlib.sha256(d.read_bytes()).hexdigest();q=json.loads((R/'request.json').read_text());q['binaries']['candidate']=h;(R/'request.json').write_text(json.dumps(q,indent=2)+'\n')
x=dict(status='PASS',job=os.environ['SLURM_JOB_ID'],tests=rows,binary_sha256=h,source_fingerprint=q['source_fingerprint']);(R/'build-validation.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x),flush=True)
