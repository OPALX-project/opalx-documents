#!/usr/bin/env python3
"""Import the separately checked full-run refits and generate the primary table."""
from pathlib import Path
import argparse,json,hashlib,shutil
import pandas as pd

R=Path(__file__).resolve().parents[1];D=R/'data/full10-20261128'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def import_results(source):
    expected=dict((name,h)for h,name in (line.split('  ',1)for line in (source/'SHA256SUMS').read_text().splitlines()))
    names=['comparison-summary.json','full10-comparison.csv']
    names += ['full10-slices-%s.csv'%e for e in [50,70,90]]
    names += ['%s/emittance-%s/%s'%(m,e,n)for m in ['rf','no-rf']for e in [50,70,90]
              for n in ['diagnostics.json','native-timing.dat','native-case.json','native-benchmark.in']]
    mapping=[(n,D/n)for n in names]
    mapping += [('full10-comparison-%s.pdf'%e,R/('figures/opalx-rf-full10-%s.pdf'%e))for e in [50,70,90]]
    mapping += [('analyze_full10.py',R/'scripts/analyze_full10.py')]
    records=[]
    for name,dest in mapping:
        assert sha(source/name)==expected[name],name
        dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(source/name,dest)
        records.append(dict(source=str(source/name),destination=str(dest.relative_to(R)),sha256=sha(dest)))
    (D/'source-provenance.json').write_text(json.dumps(dict(files=records,
        source_manifest_sha256=sha(source/'SHA256SUMS'),analysis_job=24090654,
        source_root='/flash/project_465002453/2d5-PRAB-PAPER/analysis/results/rf-full10-20261128',
        note='Selected presentation evidence; every selected file checked against complete producer manifest; raw records and full particle fits remain on LUMI'),indent=2)+'\n')


def generate():
    p=json.loads((D/'source-provenance.json').read_text())
    for item in p['files']:assert sha(R/item['destination'])==item['sha256'],item['destination']
    s=json.loads((D/'comparison-summary.json').read_text());assert s['status']=='PASS'
    assert 'skip0'in s['window'] and len(s['diagnostics'])==6
    ref=json.loads((R/'data/rf-production-60kv-20261127/comparison-summary.json').read_text())
    assert s['source_head']==ref['source_head'] and s['binary_sha256']==ref['binary_sha256']
    for item in json.loads((R/'data/rf-production-60kv-20261127/source-provenance.json').read_text())['files']:
        assert sha(R/item['destination'])==item['sha256']
    f=pd.read_csv(D/'full10-comparison.csv').sort_values('emittance');rows=[]
    for _,v in f.iterrows():
        e=int(v.emittance)
        for mode in ['rf','no-rf']:
            d=next(x for x in s['diagnostics']if x['mode']==mode and x['emittance']==e)
            assert d['status']=='PASS' and d['minimum_particles']==d['final_particles']==131072
            assert sum(d['record_count_histogram'].values())==131072
            assert set(d['record_count_histogram'])<={'79','80','81'}
            for axis in ['x','y']:
                name=('RF'if mode=='rf'else'noRF')+'_delta_Q'+axis
                assert abs(v[name]-d['extremes'][axis]['delta_Q'])<1e-12
        rows.append('%d & $%.4f$ & $%.4f$ & $\\mathbf{%.4f}$ & $\\approx%.3f$ & $%.4f$ & $\\mathbf{%.4f}$ & $%.0f$ \\\\'%
          (e,v.paper_delta_Qx,v.noRF_delta_Qx,v.RF_delta_Qx,v.paper_delta_Qy_visible_hull_approx,v.noRF_delta_Qy,v.RF_delta_Qy,v.RF_wall_s_per_turn))
    (R/'generated/short-full10-comparison.tex').write_text(r'''% Full ten-reference-turn record, no initial discard; generated from checked refits.
\begin{tabular}{rrrrrrrr}
\toprule
$\epsilon$ & \multicolumn{3}{c}{$\Delta Q_x$} & \multicolumn{3}{c}{$\Delta Q_y$} & RF time \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}
 & Zhou & No RF & RF & Zhou$^\dagger$ & No RF & RF & s/turn \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
''')
    (D/'deck-values.json').write_text(json.dumps(dict(status='PASS',analysis_job=24090654,
        method=s['method'],window=s['window'],comparison=s['comparison'],
        source_head=s['source_head'],binary_sha256=s['binary_sha256']),indent=2)+'\n')
    print('Verified six full-run refits; generated primary full10 comparison.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--import-results',type=Path);args=p.parse_args()
    if args.import_results:import_results(args.import_results)
    generate()
