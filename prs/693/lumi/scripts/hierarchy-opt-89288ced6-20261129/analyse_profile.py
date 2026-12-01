#!/usr/bin/env python3
"""Read finer geometry phases only after the unchanged RF smoke gate passes."""
from pathlib import Path
import os,json,sys,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'analysis'))
from read_timing import read_run_timing
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

PHASES=['2D5 Path Transform','2D5 Segments','2D5 Hierarchy','2D5 Project First','2D5 Project Post']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    gate=json.loads((ROOT/'smoke-validation.json').read_text());assert gate['status']=='PASS'
    base=ROOT.parent/'geometry-89288ced6-20261129'
    old=json.loads((base/'smoke-validation.json').read_text());assert old['status']=='PASS'
    req=json.loads((ROOT/'baseline-request.json').read_text())
    assert req['inputs']==json.loads((base/'baseline-request.json').read_text())['inputs']
    assert sha(Path(req['executable']))==gate['binary_sha256']==req['binary_sha256']
    rows=[];all_timers=[];checks=[]
    out=ROOT/'analysis/results/geometry-profile';out.mkdir(parents=True,exist_ok=True)
    for e,j in zip([50,70,90],sys.argv[1:]):
        case=next(c for c in gate['cases']if c['emittance']==e);assert str(case['job'])==j
        previous=next(c for c in old['cases']if c['emittance']==e)
        run=ROOT/('emittance-%s/outputs/smok-%s'%(e,j));t=read_run_timing(run)
        geom=t['timers']['2D5 Geometry']['wall_max_s'];turns=t['nominal_turns']
        assert t['ranks']==2 and case['final_particles']==131072
        expected=json.loads((run/'case.json').read_text());assert expected['max_steps']==22854
        child=0.
        for name in PHASES:
            v=t['timers'][name]['wall_max_s'];assert v>0.,name
            if name!='2D5 Path Transform':child+=v
            rows.append(dict(emittance=e,job=int(j),phase=name,wall_s=v,s_per_turn=v/turns,
                             ms_per_step=1000*v/22854,percent_geometry=100*v/geom if name!='2D5 Path Transform'else None,
                             wall_min_s=t['timers'][name]['wall_min_s']))
        residual=geom-child
        # Independent rank maxima are not additive. Retain this accounting
        # difference as a diagnostic; it is not a numerical acceptance test.
        checks.append(dict(emittance=e,job=int(j),macroparticles=131072,steps=22854,turns=turns,
            geometry_s_per_turn=geom/turns,geometry_rank_max_residual_s_per_turn=residual/turns,
            profile_main_s_per_turn=t['wall_s_per_turn'],previous_identical_smoke_main_s_per_turn=previous['timing']['wall_s_per_turn'],
            previous_identical_smoke_geometry_s_per_turn=previous['timing']['timers']['2D5 Geometry']['wall_max_s']/turns,
            native_timing_sha256=sha(run/'timing.dat')))
        for name,v in t['timers'].items():all_timers.append(dict(emittance=e,timer=name,**v))
        dest=out/('emittance-%s'%e);dest.mkdir(exist_ok=True)
        for name in ['timing.dat','benchmark.in','case.json']:
            (dest/name).write_bytes((run/name).read_bytes())
    assert len(checks)==3 and len(rows)==15
    f=pd.DataFrame(rows);f.to_csv(out/'geometry-phases.csv',index=False)
    pd.DataFrame(checks).to_csv(out/'profile-cases.csv',index=False)
    pd.DataFrame(all_timers).to_csv(out/'all-timers.csv',index=False)
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':11,'pdf.fonttype':42,'savefig.dpi':300})
    fig,ax=plt.subplots(figsize=(9,4.2),constrained_layout=True)
    labels=['Path transform (outside Geometry)','Segment preparation','Prefix + hierarchy construction','First projection','Post-migration projection']
    for i,(name,label)in enumerate(zip(PHASES,labels)):
        a=f.loc[f.phase==name,'s_per_turn'].to_numpy();avg=a.mean()
        ax.barh(i,avg,color='#3465a4');ax.errorbar(avg,i,xerr=[[avg-a.min()],[a.max()-avg]],color='black',capsize=3)
        ax.text(avg+.01*max(f.s_per_turn),i,'%.3f'%avg,va='center',fontsize=10)
    ax.set_yticks(range(len(labels)),labels);ax.invert_yaxis();ax.set_xlabel('Wall maximum per nominal turn [s]')
    ax.set_xlim(0,ax.get_xlim()[1]*1.13);ax.spines[['top','right']].set_visible(False)
    ax.set_title('PRAB geometry profile: unchanged 1.25-turn smoke decks\nMean and range over 50, 70 and 90 π mm mrad')
    for ext in ['png','pdf']:fig.savefig(out/('geometry-profile.'+ext))
    plt.close(fig)
    report=dict(status='PASS',analysis_job=os.getenv('SLURM_JOB_ID'),binary_sha256=req['binary_sha256'],
        source_fingerprint=req['source_fingerprint'],cases=checks,phases=rows,
        caveats=['Identical completed-device timers retained; ordered host prefix and device-wide bounds levels optimised.',
                 'Projection includes projection-view resizing; hierarchy includes sequential arc-length prefix.',
                 'Geometry contains all four geometry children; post-projection is also inside Migration.',
                 'Path transform is outside Geometry. Rank maxima need not add exactly.',
                 'These exact smoke decks use STAT/STEPINFO=1, unlike production=1000. Compare only identical smoke inputs.'])
    (out/'profile-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    lines=['# Optimised geometry profile','',
        '| Phase (s/nominal turn) | 50 | 70 | 90 |','|---|---:|---:|---:|']
    for name in PHASES:
        a=f.loc[f.phase==name].sort_values('emittance');lines.append('| %s | %s |'%(name,' | '.join('%.4f'%v for v in a.s_per_turn)))
    lines += ['','All three unchanged smoke cases passed RF gaps, retention and longitudinal checks.',
        '131072 particles,22854steps,2MPI/2GPU; same128x128x763mesh,20psstep,batch128.',
        'Hierarchy contains prefix/tree construction; both projections include any view resizing.',
        'Path transformation is outside Geometry; post-projection is also inside Migration.',
        'Timers add synchronization overhead. Smoke diagnostics are every step; production diagnostics are every1000steps.',
        'Only short profiles were run; no production was submitted.']
    (out/'PROFILE.md').write_text('\n'.join(lines)+'\n')
    files=sorted(p for p in out.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
    (out/'SHA256SUMS').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(out))for p in files))
    print((out/'PROFILE.md').read_text());print('GEOMETRY PROFILE PASS',flush=True)

if __name__=='__main__':main()
