#!/usr/bin/env python3
"""Stream lightweight native progress for this active task; submits nothing."""
from pathlib import Path
import json,re,subprocess,time,datetime
ROOT=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/hierarchy-opt-89288ced6-20261129')


def tail(path,size=65536):
    if not path.exists():return ''
    with path.open('rb')as f:
        f.seek(max(0,path.stat().st_size-size));return f.read().decode('utf-8','replace')


def snapshot():
    state=json.loads((ROOT/'profile-state.json').read_text())
    ids=[state['build_job']]+list(state['gates'].values())+list(state['smokes'].values())+list(state['production'].values())
    process=subprocess.run(['squeue','-j',','.join(ids),'-h','-o','%i|%j|%T|%M|%R'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True)
    runs=[]
    key='production'if state['production']else'smokes';mode='prod'if key=='production'else'smok'
    for e,job in sorted(state[key].items()):
        run=ROOT/('emittance-%s/outputs/%s-%s'%(e,mode,job));case_path=run/'case.json'
        case=json.loads(case_path.read_text())if case_path.exists()else{}
        steps=re.findall(r'Step\s+(\d+)\s+container\[',tail(run/'run.log'))
        count=int(steps[-1])+1 if steps else 0
        done=(run/'COMPLETED').exists()
        if done:count=case.get('max_steps',count)
        item=dict(emittance=int(e),job=job,mode=mode,completed_steps=count,maximum_steps=case.get('max_steps'),completed=done)
        if case:item.update(percent=round(100*count/case['max_steps'],2),nominal_turns=round(count*case['dt_s']/case['reference_period_s'],3))
        if (run/'benchmark.stat').exists():
            p=run/'benchmark.stat'
            with p.open()as f:header=f.read(32768)
            names=[re.search(r'name\s*=\s*([^,\s]+)',m)[1].strip('"')for m in re.findall(r'&column\s+(.*?)&end',header,re.S)]
            for line in reversed(tail(p,8192).splitlines()):
                fields=line.split()
                if len(fields)==len(names)and 'numParticles'in names:
                    try:item['last_reported_particles']=int(float(fields[names.index('numParticles')]));break
                    except ValueError:pass
        runs.append(item)
    status=state['status']
    if status=='BUILD_RUNNING' and (ROOT/'build-validation.json').exists():status='BUILD_PASS'
    summary=ROOT/'analysis/results/geometry-profile/comparison-summary.json'
    if summary.exists():status='COMPLETE'if json.loads(summary.read_text())['status']=='PASS'else'FAILED'
    physics=ROOT/'smoke-validation.json'
    if physics.exists()and json.loads(physics.read_text())['status']=='FAIL':status='FAILED'
    if not process.stdout.strip()and status not in ['COMPLETE','BUILD_PASS']:
        accounting=subprocess.check_output(['sacct','-j',','.join(ids),'--noheader','--parsable2','--format=JobIDRaw,State,ExitCode'],universal_newlines=True)
        terminal=['FAILED','TIMEOUT','CANCELLED','OUT_OF_MEMORY','NODE_FAIL']
        if any(v.split('|')[0]in ids and any(t in v.split('|')[1]for t in terminal)for v in accounting.splitlines()):status='FAILED'
    compile_tail=tail(ROOT/('logs/compile-%s.log'%state['build_job']),1024)[-700:]if status=='BUILD_RUNNING'else''
    return dict(compile_tail=compile_tail,UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=status,queue=process.stdout.strip().splitlines(),runs=runs)


if __name__=='__main__':
    while True:
        try:report=snapshot();print(json.dumps(report),flush=True)
        except Exception as exc:print(json.dumps(dict(watch_error=repr(exc))),flush=True);time.sleep(30);continue
        if report['status']in ['COMPLETE','FAILED','BUILD_PASS']:break
        time.sleep(30)
