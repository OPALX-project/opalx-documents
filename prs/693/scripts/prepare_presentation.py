#!/usr/bin/env python3
"""Copy verified inputs/results and generate editable LaTeX tables for the deck."""
from pathlib import Path
import json,shutil,hashlib
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parents[1]
OPAL=Path('/Users/adelmann/git/opalx')
DATA=HERE/'data';GEN=HERE/'generated';FIG=HERE/'figures'
for p in (DATA,GEN,FIG):p.mkdir(exist_ok=True)
new=OPAL/'output/prab-pr693-20261124/results'
old=OPAL/'output/prab-kv-tunes-20261117/results/raw'
inputs=OPAL/'output/prab-kv-tunes-20261117'
owned=[]
def copy(src,dst):
    shutil.copy2(src,dst);owned.append(str(dst.relative_to(HERE)))
for eps,nd,od,inp in ((50,new/'benchmark',old,inputs/'package'),(70,new/'benchmark/emittance-70',old/'emittance-70',inputs/'package-70'),(90,new/'benchmark/emittance-90',old/'emittance-90',inputs/'package-90')):
    copy(nd/'comparison-summary.json',DATA/('pr693-{}.json'.format(eps)))
    copy(od/'comparison-summary.json',DATA/('previous-{}.json'.format(eps)))
    copy(inp/'space-charge.json',DATA/('case-{}.json'.format(eps)))
    copy(nd/'kv-tune-comparison.pdf',FIG/('pr693-{}-footprint.pdf'.format(eps)))
copy(new/'benchmark/PR693-paper-previous-comparison.csv',DATA/'build-comparison.csv')
copy(new/'bare-validation.json',DATA/'bare-validation.json')
copy(new/'soak-validation.json',DATA/'soak-validation.json')

def table(name,cols,header,rows):
    text='\\begin{tabular}{'+cols+'}\n\\toprule\n'+header+' \\\\\n\\midrule\n'+'\n'.join(' & '.join(str(v) for v in row)+' \\\\' for row in rows)+'\n\\bottomrule\n\\end{tabular}\n'
    (GEN/name).write_text(text);owned.append(str((GEN/name).relative_to(HERE)))

d=pd.read_csv(DATA/'build-comparison.csv');assert len(d)==3
assert abs(d.PR693_minus_previous_Qx).max()<3e-9
rows=[]
for _,x in d.iterrows():
    rows.append([int(x.emittance_pi_mm_mrad),'{:.6f}'.format(x.paper_delta_Qx),'{:.6f}'.format(x.previous_opalx_delta_Qx_core_median),'{:.6f}'.format(x.opalx_delta_Qx_core_median),'{:.1f}\\%'.format(x.shift_magnitude_shortfall_percent)])
table('build-comparison.tex','rrrrr',r'$\epsilon$ & Paper PIC $\Delta Q_x$ & Previous $\Delta Q_x$ & PR \#693 $\Delta Q_x$ & Smaller magnitude',rows)
rows=[]
for eps in (50,70,90):
    for build,label in (('previous','Previous'),('pr693',r'PR \#693')):
        s=json.loads((DATA/('{}-{}.json'.format(build,eps))).read_text());x=s['core']['x'];y=s['core']['y']
        assert s['space_charge']['final_particles']==131072 and s['space_charge']['particle_loss_fraction']==0
        rows.append([eps,label,'{:.6f}'.format(x['core_tunes']['median']),'{:.6f}'.format(y['core_tunes']['median']),'{:.6f}'.format(x['core_shift_from_bare']['median']),'{:.6f}'.format(y['core_shift_from_bare']['median'])])
table('full-tunes.tex','rlrrrr',r'$\epsilon$ & Build & $\widetilde Q_x$ & $\widetilde Q_y$ & $\widetilde{\Delta Q_x}$ & $\widetilde{\Delta Q_y}$',rows)
rows=[]
for eps in (50,70,90):
    s=json.loads((DATA/('pr693-{}.json'.format(eps))).read_text());p=s['paper'];x=s['core']['x']
    rows.append([eps,'{:.4f}'.format(p['Qx_PIC']),'{:.4f}'.format(p['Qx_theory']),'{:.5f}'.format(x['core_tunes']['q01']),'{:.5f}'.format(x['core_tunes']['median']),'{:.5f}'.format(x['core_tunes']['minimum'])])
table('estimator-comparison.tex','rrrrrr',r'$\epsilon$ & Paper PIC & Paper theory & OPALX 1st perc. & OPALX median & OPALX minimum',rows)
rows=[]
for _,x in d.iterrows():
    rows.append([int(x.emittance_pi_mm_mrad),'{:.2f}'.format(x.previous_runtime_per_turn_s/60),'{:.2f}'.format(x.runtime_per_turn_s/60),'{:+.1f}\\%'.format(100*(x.runtime_per_turn_s/x.previous_runtime_per_turn_s-1))])
table('runtime.tex','rrrr',r'$\epsilon$ & Previous [min/turn] & PR \#693 [min/turn] & Change',rows)
# Turn windows arrive from the independent reanalysis of the stored HDF5 records.
window=DATA/'turn-window-summary.csv'
if window.exists():
    owned.extend(['data/turn-window-summary.csv','data/turn-window-summary.json'])
    w=pd.read_csv(window);assert len(w)==24
    def row(e,label):
        x=w[(w.emittance_pi_mm_mrad==e)&(w.window==label)&(w.axis=='x')].iloc[0]
        y=w[(w.emittance_pi_mm_mrad==e)&(w.window==label)&(w.axis=='y')].iloc[0]
        return [e,int(x.fit_turns),*['{:.6f}'.format(z) for z in (x.median_Q,y.median_Q,x.median_delta_Q,y.median_delta_Q)]]
    rows=[row(e,label) for e in (50,70,90) for label in ('after2_first4','after2_first6','after2_full8')]
    table('cumulative-windows.tex','rrrrrr',r'$\epsilon$ & Fit turns & $\widetilde Q_x$ & $\widetilde Q_y$ & $\widetilde{\Delta Q_x}$ & $\widetilde{\Delta Q_y}$',rows)
    rows=[]
    for e in (50,70,90):
        for label,offset in (('after2_first4',2),('after6_last4',6)):
            z=row(e,label);z[1]='{} + 4'.format(offset);rows.append(z)
    table('early-late-windows.tex','rrrrrr',r'$\epsilon$ & Offset + fit turns & $\widetilde Q_x$ & $\widetilde Q_y$ & $\widetilde{\Delta Q_x}$ & $\widetilde{\Delta Q_y}$',rows)
    for e in (50,70,90):
        for axis in ('x','y'):
            v=w[(w.emittance_pi_mm_mrad==e)&(w.axis==axis)&(w.window=='after2_full8')].iloc[0]
            s=json.loads((DATA/('pr693-{}.json'.format(e))).read_text());assert abs(v.median_Q-s['core'][axis]['core_tunes']['median'])<1e-9
    rows=[]
    for e in (50,70,90):
        for label in ('after2_first4','after2_first6','after2_full8'):
            x=w[(w.emittance_pi_mm_mrad==e)&(w.window==label)&(w.axis=='x')].iloc[0];y=w[(w.emittance_pi_mm_mrad==e)&(w.window==label)&(w.axis=='y')].iloc[0]
            rows.append([e,int(x.fit_turns),'{:.1f}\\%'.format(100*x.window_quality_fraction),'{:.1f}\\%'.format(100*y.window_quality_fraction)])
    table('window-quality.tex','rrrr',r'$\epsilon$ & Fit turns & Horizontal passing & Vertical passing',rows)
provenance=dict(created_date='2026-11-25',paper={'title':'Space charge modeling method in 2.5D for scaling fixed-field alternating-gradient accelerators','authors':'K. Zhou et al.','journal':'Physical Review Accelerators and Beams 29,113301(2026)','doi':'10.1103/q1xb-z29j','relevant_sections':['VI C / Figure6','TableI']},pr_head='d7ed5ed2ec9491923bc8e6feb4170a5b750ea0b8',pr_binary_sha256='4017a9e5b489e7a7b5192a22a3989a9f70c0296b7617f6040433140a2f45edfd',previous_build='7cd3adb1210609afde33d57c816daf998a7756bf plus recorded FFT2D5 Alltoall and IPPL metadata fence patches',pyffa_commit='2cca56b5ce6fdcfab35dde63fa1f99eb932c09ed',remote_root='/flash/project_465002453/2d5-PRAB-PAPER/pr693-20261124',jobs={'recovery':24005085,'charged':[23987185,23987187,23987189],'controls':[23987186,23987188,23987190],'analysis':23987191,'turn_windows':24015477},window_definition='8 samples/particle revolution, offset16 samples, cumulative32/48/64 samples; late4turn offset48. Cohorts fixed per axis to full8turn quality-screened core; no shorter-window refiltering.',catalog_note='Creation date is explicit here. PR-local catalog records follow existing prs entries with date:null.',sha256={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in sorted(set(owned))})
(DATA/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
(HERE/'generated-assets.json').write_text(json.dumps(sorted(set(owned+['data/provenance.json'])),indent=2)+'\n')
print('Generated {} files; windows present:{}'.format(len(set(owned)),window.exists()))
