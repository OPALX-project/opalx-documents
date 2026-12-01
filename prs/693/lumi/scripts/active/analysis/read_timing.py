#!/usr/bin/env python3
"""Read OPALX timing.dat; report mainTimer wall maximum and average time per turn."""
from pathlib import Path
import argparse,json,math,re

def read_timing(path):
    path=Path(path);timers={}
    for line in path.read_text().splitlines():
        m=re.match(r'^(.*?)\.{2,}\s+(\d+)\s+(.+)$',line.strip())
        if not m:continue
        name=m[1].strip();values=[float(x) for x in m[3].split()]
        assert len(values) in (1,3),(path,line)
        item=timers.setdefault(name,dict(ranks=int(m[2])))
        if len(values)==1:item['wall_total_s']=values[0]
        else:item.update(wall_max_s=values[0],wall_min_s=values[1],wall_avg_s=values[2])
    main=timers['mainTimer'];wall=main.get('wall_max_s',main.get('wall_total_s'))
    assert wall is not None and math.isfinite(wall) and wall>0,path
    return dict(file=str(path),main_wall_s=wall,ranks=main['ranks'],timers=timers,
                timing_scope='OPALX mainTimer wall maximum; includes startup/warmup, excludes external srun launch overhead')

def read_run_timing(run):
    run=Path(run);result=read_timing(run/'timing.dat')
    case=json.loads((run/'case.json').read_text())
    turns=case['max_steps']*case['dt_s']/case['reference_period_s']
    assert turns>0
    result.update(nominal_turns=turns,wall_s_per_turn=result['main_wall_s']/turns,
                  normalization='Total mainTimer wall maximum divided by nominal tracked turns; startup/warmup included')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cases',type=Path,default=Path(__file__).resolve().parent/'cases')
    p.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'results/timing-summary.json')
    a=p.parse_args();rows=[]
    for e in [50,70,90]:
        for mode in ['space-charge','space-charge-off']:
            report=read_run_timing(a.cases/f'emittance-{e}'/'runs'/mode)
            rows.append(dict(emittance=e,mode=mode,**report))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(rows,indent=2)+'\n')
    for row in rows:print('{} {}: {:.3f}s total, {:.3f}s/turn (startup included)'.format(row['emittance'],row['mode'],row['main_wall_s'],row['wall_s_per_turn']))
