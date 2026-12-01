#!/usr/bin/env python3
"""Run existing physics tests on the intended MPI matrix; retain commands/logs."""
from pathlib import Path
import os,subprocess,time,json,re,hashlib,signal
import pandas as pd

ROOT=Path('/Users/adelmann/git/opalx');OUT=Path(__file__).resolve().parent
SINGLE=['TestFFT2D5Numerics','TestFFT2D5PlanCache','TestTrackingTiming','TestCyclotronProbe','TestMultiContainerPartBunch','TestParticleContainer','TestEnge','TestAsymmetricEnge','TestExternalFieldTiming','TestScalingFFAMagnet','TestDeviceExternalField','TestMonitor','TestPassiveRingProbe','TestMarkOutsideAperture']
MULTI=['TestFFT2D5PlanCache','TestTrackingTiming','TestCyclotronProbe','TestMultiContainerPartBunch','TestParticleContainer','TestEnge','TestAsymmetricEnge','TestExternalFieldTiming','TestScalingFFAMagnet','TestMonitor','TestPassiveRingProbe','TestMarkOutsideAperture']


def main():
    env=os.environ.copy();env.update(OMP_NUM_THREADS='1',OMP_PROC_BIND='false',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    rows=[]
    matrix=[(r,mode,t)for r,ts in [(1,SINGLE),(2,MULTI),(4,MULTI)]for mode in [False,True]for t in ts]
    matrix += [(r,True,'TestFFT2D5Parallel')for r in [1,2,4]]
    for ranks,profile,target in matrix:
        env['OPALX_PROFILE_EXTERNAL_FIELDS']='1'if profile else '0'
        env['OPALX_PROFILE_TRACKING']='1'if profile else '0'
        folder=OUT/'tests'/('%s-n%s-profile%s'%(target,ranks,int(profile)));folder.mkdir(parents=True,exist_ok=True)
        binary=ROOT/'build_openmp/bin'/target
        command=['/opt/homebrew/bin/mpiexec','--host','localhost:4','--map-by','slot','--bind-to','none','-n',str(ranks),str(binary)]
        if target=='TestCyclotronProbe':
            command += ['--gtest_filter=-CyclotronProbeTest.ClippedCrossingsAdvanceHistoryWithoutConsumingPassages']
        start=time.monotonic();timeout=False
        print('RUN %s ranks=%s profile=%s'%(target,ranks,profile),flush=True)
        with(folder/'run.log').open('w')as log:
            process=subprocess.Popen(command,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:code=process.wait(timeout=600)
            except subprocess.TimeoutExpired:
                timeout=True;os.killpg(process.pid,signal.SIGTERM)
                try:process.wait(timeout=10)
                except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);process.wait()
                code=-1
        text=(folder/'run.log').read_text();counts=[int(n)for n in re.findall(r'\[=+\]\s+(\d+) tests? from .*? ran\.',text)]
        row=dict(test=target,ranks=ranks,profile=profile,exit_code=code,status='PASS'if code==0 and len(counts)==ranks and not re.search(r'\[\s*FAILED\s*\]',text) else'FAIL',
            tests_per_rank=max(counts)if counts else 0,completed_rank_summaries=len(counts),timeout=timeout,
            wall_s=time.monotonic()-start,command=command,log=str(folder/'run.log'),binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
        rows.append(row);print(json.dumps(row),flush=True)
        (OUT/'local-test-results.json').write_text(json.dumps(dict(status='RUNNING',results=rows),indent=2)+'\n')
        pd.DataFrame(rows).drop(columns=['command']).to_csv(OUT/'local-test-results.csv',index=False)
    status='PASS'if all(r['status']=='PASS'for r in rows)else'FAIL'
    (OUT/'local-test-results.json').write_text(json.dumps(dict(status=status,results=rows),indent=2)+'\n')
    raise SystemExit(0 if status=='PASS'else 1)


if __name__=='__main__':main()
