"""Run the relevant unchanged physics suites with exact commands and logs."""
from pathlib import Path
import os, subprocess, time, json, re, hashlib
import pandas as pd
R=Path('/Users/adelmann/git/opalx'); O=Path(__file__).resolve().parent
rows=[];env=os.environ.copy();env.update(OMP_NUM_THREADS='1',OMP_PROC_BIND='false',OPENBLAS_NUM_THREADS='1',OPALX_PROFILE_EXTERNAL_FIELDS='0',OPALX_PROFILE_TRACKING='0')
for ranks in [1,2,4]:
    names=['TestEnge','TestAsymmetricEnge','TestScalingFFAMagnet','TestFFT2D5Parallel','TestDeviceExternalField','TestVariableRFCavity','TestCoordinateSystemTrafo']
    if ranks==1:names+=['TestBorisMidpoint','TestPassiveRingProbe']
    for name in names:
        folder=O/'tests'/('%s-n%d'%(name,ranks));folder.mkdir(parents=True,exist_ok=True)
        binary=R/'build_openmp/bin'/name
        command=['/opt/homebrew/bin/mpiexec','--host','localhost:4','--map-by','slot','--bind-to','none','-n',str(ranks),str(binary)]
        start=time.monotonic()
        with (folder/'run.log').open('w') as f:
            p=subprocess.run(command,cwd=folder,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=300)
        text=(folder/'run.log').read_text();summaries=re.findall(r'\[=+\]\s+(\d+) tests? from .*? ran\.',text)
        status='PASS' if p.returncode==0 and len(summaries)==ranks and not re.search(r'\[\s*FAILED\s*\]',text) else 'FAIL'
        row=dict(test=name,ranks=ranks,status=status,exit_code=p.returncode,rank_summaries=len(summaries),tests_per_rank=max(map(int,summaries)) if summaries else 0,wall_s=time.monotonic()-start,command=command,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
        rows.append(row);print(json.dumps(row),flush=True)
        (O/'local-test-results.json').write_text(json.dumps(dict(status='RUNNING',results=rows),indent=2)+'\n')
        if status!='PASS':raise RuntimeError(row)
(O/'local-test-results.json').write_text(json.dumps(dict(status='PASS',results=rows),indent=2)+'\n');pd.DataFrame(rows).to_csv(O/'local-test-results.csv',index=False)
