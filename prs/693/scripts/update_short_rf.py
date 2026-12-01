#!/usr/bin/env python3
"""Import verified RF evidence and regenerate the compact Beamer comparison.

Default operation uses the bundled data and does not track particles or refit
tunes. --import-results accepts the completed LUMI analysis output directory.
"""
from pathlib import Path
import argparse, hashlib, json, shutil
import numpy as np
import pandas as pd

R=Path(__file__).resolve().parents[1]
D=R/'data/rf-production-60kv-20261127'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def import_results(source):
    # Validate the complete producer bundle before selecting presentation assets.
    for line in (source/'SHA256SUMS').read_text().splitlines():
        expected,name=line.split('  ',1)
        assert sha(source/name)==expected,name
    D.mkdir(exist_ok=True)
    records=[]
    names=['comparison-summary.json','paper-and-previous-comparison.csv',
           'cohort-and-tail-checks.csv','extreme-particle-fit-checks.json','analysis-request.json']
    names += ['emittance-%s/%s'%(e,n) for e in [50,70,90] for n in
              ['diagnostics.json','comparison.json','native-timing.dat','native-case.json',
               'native-input.in','max-depression-slices.csv']]
    for name in names:
        dest=D/name;dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/name,dest)
        records.append(dict(source=str(source/name),destination=str(dest.relative_to(R)),sha256=sha(dest)))
    for e in [50,70,90]:
        src=source/('emittance-%s/paper-comparison.pdf'%e)
        dest=R/('figures/opalx-rf-60kv-%s.pdf'%e)
        shutil.copyfile(src,dest)
        records.append(dict(source=str(src),destination=str(dest.relative_to(R)),sha256=sha(dest)))
    producer=R/'scripts/analyze_rf_production.py'
    shutil.copyfile(source/'analyze_rf_production.py',producer)
    records.append(dict(source=str(source/'analyze_rf_production.py'),destination=str(producer.relative_to(R)),sha256=sha(producer)))
    (D/'source-provenance.json').write_text(json.dumps(dict(
        science_bundle=str(source),science_bundle_manifest_sha256=sha(source/'SHA256SUMS'),
        lumi_result_root='/flash/project_465002453/2d5-PRAB-PAPER/analysis/results/rf-production-60kv-20261127',
        files=records),indent=2)+'\n')


def regenerate():
    provenance=json.loads((D/'source-provenance.json').read_text())
    for item in provenance['files']:
        assert sha(R/item['destination'])==item['sha256'],item['destination']
    s=json.loads((D/'comparison-summary.json').read_text())
    oldroot=R/'data/production-f8ac63538915'
    previous=json.loads((oldroot/'comparison-summary.json').read_text())
    assert s['status']==previous['status']=='PASS'
    assert s['source_head']==previous['source_head']=='f8ac635389152f906f0df022978e6a834e671ba0'
    assert s['binary_sha256']==previous['binary_sha256']
    assert sha(oldroot/'paper-comparison.csv')==s['comparison_source_sha256']['previous_no_RF']
    assert sha(R/'data/zhou-fig6-digitized-hulls.csv')==s['comparison_source_sha256']['zhou_hull']
    frame=pd.read_csv(D/'paper-and-previous-comparison.csv').sort_values('emittance_pi_mm_mrad')
    old=pd.read_csv(oldroot/'paper-comparison.csv')
    rows=[];values=[]
    for _,v in frame.iterrows():
        e=int(v.emittance_pi_mm_mrad)
        prior=old.loc[old.emittance_pi_mm_mrad==e].iloc[0]
        for axis in ['x','y']:
            assert abs(v['previous_delta_Q'+axis]-prior['delta_Q'+axis+'_maximum_depression'])<1e-12
        assert abs(v.previous_wall_s_per_turn-prior.wall_s_per_turn)<1e-9
        diagnostic=next(x for x in s['diagnostics'] if x['emittance']==e)
        assert diagnostic['status']=='PASS' and diagnostic['final_particles']==diagnostic['minimum_particles']==131072
        assert diagnostic['integration_steps']==182825 and diagnostic['lost_particles']==0
        case=json.loads((D/('emittance-%s/native-case.json'%e)).read_text())
        assert case['dt_s']==2e-11 and case['mesh']==[128,128,763]
        assert case['magnetic_MAX_Y_POWER']==5 and case['macroparticles']==131072
        assert case['rf']['gap_count']==2 and case['rf']['voltage_per_gap_V']==60000
        assert case['rf']['gap_length_m']==.05 and case['rf']['synchronous_phase_rad']==0
        assert case['rms_kinetic_energy_spread_MeV']==.6 and 'NONE' in case['longitudinal_field']
        assert abs(case['nominal_turns']-10)<1e-5
        rows.append('%d & $%.4f$ & $%.4f$ & $\\mathbf{%.4f}$ & $\\approx%.3f$ & $%.4f$ & $\\mathbf{%.4f}$ & $%.0f$ \\\\'%
            (e,v.paper_delta_Qx,v.previous_delta_Qx,v.delta_Qx_maximum_depression,
             v.paper_delta_Qy_visible_hull_approx,v.previous_delta_Qy,v.delta_Qy_maximum_depression,v.wall_s_per_turn))
        values.append(dict(emittance=e,RF_delta_Qx=float(v.delta_Qx_maximum_depression),
            RF_delta_Qy=float(v.delta_Qy_maximum_depression),previous_delta_Qx=float(v.previous_delta_Qx),
            previous_delta_Qy=float(v.previous_delta_Qy),zhou_delta_Qx=float(v.paper_delta_Qx),
            zhou_delta_Qy_visible_hull_approx=float(v.paper_delta_Qy_visible_hull_approx),
            RF_wall_s_per_turn=float(v.wall_s_per_turn),previous_wall_s_per_turn=float(v.previous_wall_s_per_turn)))
    table=r'''% Generated by scripts/update_short_rf.py from verified producer results.
\begin{tabular}{rrrrrrrr}
\toprule
$\epsilon$ & \multicolumn{3}{c}{$\Delta Q_x$} & \multicolumn{3}{c}{$\Delta Q_y$} & RF time \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}
 & Zhou & No RF & RF & Zhou$^\dagger$ & No RF & RF & s/turn \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
'''
    (R/'generated/short-rf-comparison.tex').write_text(table)
    (D/'deck-values.json').write_text(json.dumps(dict(
        status='PASS',date='2026-11-28',source_head=s['source_head'],binary_sha256=s['binary_sha256'],
        production_jobs=[x['job'] for x in s['diagnostics']],analysis_job=24088871,
        method='Minimum accepted tune in abs(initial s)<0.15m minus magnetic-only COF bare tune; 64 samples after16; unchanged cuts; no median',
        parameter_checks='Three native case JSON files: two60kV/.05m gaps,h1,synchronous phase0,.6MeVrms,131072,20ps,128x128x763,MAXY5,EzNONE,10turns',
        comparison=values),indent=2)+'\n')
    print('Verified RF/no-RF/PIC sources and regenerated three comparison rows.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--import-results',type=Path)
    args=parser.parse_args()
    if args.import_results:import_results(args.import_results)
    regenerate()
