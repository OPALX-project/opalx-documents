#!/usr/bin/env python3
"""Idempotent Slurm stage transitions for the explicitly authorised RF study."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,traceback,datetime,shlex

ROOT=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/master-89288ced6-20261129')
STATE=ROOT/'pipeline-state.json'


def save(state):
    state['updated_UTC']=datetime.datetime.now(datetime.timezone.utc).isoformat()
    temp=STATE.with_suffix('.tmp');temp.write_text(json.dumps(state,indent=2)+'\n');temp.replace(STATE)


def submit(arguments):
    # Analysis uses Cray Python; tracking retains the native login environment.
    # Unload that analysis module in the submission child before exporting env.
    shell='module unload cray-python/3.11.7 >/dev/null 2>&1 || true\nunset PYTHONPATH NUMBA_CACHE_DIR MPLCONFIGDIR XDG_CACHE_HOME NAFF_WORKERS\ncd '+shlex.quote(str(ROOT))+'\n'+shlex.join(['sbatch','--parsable',*arguments])
    result=subprocess.run(['bash','-lc',shell],cwd=ROOT,capture_output=True,text=True,check=True)
    value=result.stdout.strip().splitlines()[-1].split(';')[0];assert value.isdigit(),result.stdout
    return value


def followup(state,name,phase,dependencies):
    if name not in state['gates']:
        state['gates'][name]=submit(['--job-name=prab-'+name,'--dependency=afterany:'+':'.join(dependencies),'pipeline.sbatch',phase])
        save(state)


def launch_cases(state,key,mode):
    jobs=state.setdefault(key,{})
    for e in [50,70,90]:
        if str(e)not in jobs:
            jobs[str(e)]=submit(['--job-name=prab-master-%s-%s'%(mode,e),'run.sbatch',str(e),mode]);save(state)
    return [jobs[str(e)]for e in [50,70,90]]


def main():
    phase=sys.argv[1];state=json.loads(STATE.read_text());state['active_gate']=os.getenv('SLURM_JOB_ID');state['phase']=phase;save(state)
    try:
        if phase=='after-build':
            build=json.loads((ROOT/'build-validation.json').read_text());assert build['status']=='PASS'and build['job']==state['build_job']
            assert build['source_fingerprint']==state['source_fingerprint']
            assert hashlib.sha256((ROOT/'bin/opalx').read_bytes()).hexdigest()==build['binary_sha256']
            state['binary_sha256']=build['binary_sha256'];state['build_tests']='PASS'
            ids=launch_cases(state,'smokes','smok');state['status']='SMOKES_RUNNING';save(state)
            followup(state,'smoke-gate','after-smokes',ids)
        elif phase=='after-smokes':
            ids=[state['smokes'][str(e)]for e in [50,70,90]]
            with(ROOT/'logs/smoke-validation.log').open('w')as f:
                subprocess.run([sys.executable,'validate_outputs.py','smok',*ids],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
            gate=json.loads((ROOT/'smoke-validation.json').read_text());assert gate['status']=='PASS'and gate['binary_sha256']==state['binary_sha256']
            state['smoke_physics']='PASS';save(state)
            ids=launch_cases(state,'production','prod');state['status']='PRODUCTION_RUNNING';save(state)
            followup(state,'production-gate','after-production',ids)
        elif phase=='after-production':
            ids=[state['production'][str(e)]for e in [50,70,90]]
            with(ROOT/'logs/production-validation.log').open('w')as f:
                subprocess.run([sys.executable,'validate_outputs.py','prod',*ids],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
            gate=json.loads((ROOT/'baseline-results.json').read_text());assert gate['status']=='PASS'
            state['production_validation']='PASS';state['status']='NAFF_RUNNING';save(state)
            with(ROOT/'logs/naff-comparison.log').open('w')as f:
                subprocess.run([sys.executable,'analyze_baseline_naff.py'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
            final=json.loads((ROOT/'analysis/results/naff-comparison/comparison-summary.json').read_text());assert final['status']=='PASS'
            state['status']='COMPLETE';state['comparison']=final['comparison'];save(state)
        else:raise ValueError(phase)
    except Exception:
        state['status']='FAILED';state['failed_phase']=phase;state['traceback']=traceback.format_exc();save(state);raise
    print(json.dumps(state),flush=True)


if __name__=='__main__':main()
