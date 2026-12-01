#!/usr/bin/env python3
"""Read completed baseline output; validate smokes or report production timing.dat."""
from pathlib import Path
import os,sys,json,csv,argparse,traceback
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-baseline-mpl')
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'analysis'))
import numpy as np
import h5py
from validate_rf_smokes import immutable,case_check,stats,digest,TOLERANCES
from read_timing import read_run_timing


def production(e,job,request):
    run=ROOT/('emittance-%s/outputs/prod-%s'%(e,job));assert (run/'COMPLETED').exists()
    assert (run/'binary.sha256').read_text().split()[0]==request['binary_sha256']
    snap=run/'input-snapshot'
    mapping={'lattice.in':'lattice.in','emittance-%s-particles.dat'%e:'emittance-%s-particles.dat'%e,
        'emittance-%s/emittance-%s-prod.in'%(e,e):'benchmark.in',
        'emittance-%s/emittance-%s-prod.json'%(e,e):'case.json',
        'emittance-%s/reference-path.dat'%e:'reference-path.dat',
        'analysis/emittance-%s-source-labels.npz'%e:'emittance-%s-source-labels.npz'%e}
    for source,copied in mapping.items():assert digest(snap/copied)==request['inputs'][source],source
    case=json.loads((run/'case.json').read_text());assert case['max_steps']==182825 and case['macroparticles']==131072
    with np.load(str(snap/('emittance-%s-source-labels.npz'%e)))as labels:expected=np.sort(labels['id'])
    with h5py.File(str(run/'benchmark.h5'),'r')as f:
        g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
        assert np.array_equal(np.sort(g['id'][:]),expected)
        for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all(),key
        final_time=float(np.ravel(g.attrs['TIME'])[0]);assert abs(final_time-case['max_steps']*case['dt_s'])<1.1*case['dt_s']
    timing=read_run_timing(run)
    return dict(status='PASS',emittance=e,job=job,run=str(run),final_particles=131072,
        final_time_s=final_time,stats=stats(run/'benchmark.stat'),timing=timing)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['smok','prod']);p.add_argument('jobs',nargs=3,type=int)
    args=p.parse_args();request=json.loads((ROOT/'baseline-request.json').read_text());immutable(ROOT,request)
    out=ROOT/'analysis/results'/args.mode;out.mkdir(parents=True,exist_ok=True)
    report=dict(status='FAIL',mode=args.mode,binary_sha256=request['binary_sha256'],
        source_fingerprint=request['source_fingerprint'],tolerances=TOLERANCES if args.mode=='smok'else None,cases=[])
    for e,job in zip([50,70,90],args.jobs):
        try:
            result=case_check(ROOT,dict(emittance=e,job=job),out)if args.mode=='smok'else production(e,job,request)
        except Exception:
            result=dict(status='FAIL',emittance=e,job=job,traceback=traceback.format_exc())
        report['cases'].append(result)
    if all(v['status']=='PASS'for v in report['cases']):report['status']='PASS'
    dest=ROOT/('smoke-validation.json'if args.mode=='smok'else'baseline-results.json')
    dest.write_text(json.dumps(report,indent=2)+'\n')
    if report['status']=='PASS':
        rows=[]
        for case in report['cases']:
            t=case['timing'];timers=t['timers'];turns=t['nominal_turns']
            row=dict(emittance=case['emittance'],job=case['job'],macroparticles=case['final_particles'],
                nominal_turns=turns,main_wall_s=t['main_wall_s'],main_s_per_turn=t['wall_s_per_turn'])
            for name,col in [('2D5 First Solve','first_solve_s'),('2D5 Solve','steady_solver_s_per_turn'),('2D5 Poisson','poisson_s_per_turn'),('2D5 Migration','migration_s_per_turn')]:
                assert name in timers,name
                value=timers[name].get('wall_max_s',timers[name].get('wall_total_s'))
                row[col]=value if name=='2D5 First Solve'else value/turns
            rows.append(row)
        with(ROOT/('smoke-timing.csv'if args.mode=='smok'else'baseline-timing.csv')).open('w')as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps(dict(status=report['status'],file=str(dest),cases=len(report['cases']))))
    raise SystemExit(0 if report['status']=='PASS'else 1)


if __name__=='__main__':main()
