#!/usr/bin/env python3
"""Import verified DBA-NAFF full-run evidence and build editable Beamer tables."""
from pathlib import Path
import argparse,json,hashlib,shutil,zipfile
import pandas as pd

R=Path(__file__).resolve().parents[1];D=R/'data/naff-full10-20261128'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def import_results(source):
    expected=dict((n,h)for h,n in (s.split('  ',1)for s in (source/'SHA256SUMS').read_text().splitlines()))
    names=['comparison-summary.json','naff-comparison.csv','method-comparison.csv','dba-library-hashes.json','paired-frequency-difference-histogram.csv']
    names+=['full10-slices-%s.csv'%e for e in [50,70,90]]
    names+=['%s/emittance-%s/%s'%(m,e,n)for m in ['rf','no-rf']for e in [50,70,90]
            for n in ['diagnostics.json','extreme-and-disagreement-particles.csv','extreme-traces.npz']]
    mapping=[(n,D/n)for n in names]
    mapping += [('naff-footprint-%s.pdf'%e,R/('figures/opalx-naff-full10-%s.pdf'%e))for e in [50,70,90]]
    mapping += [('paired-frequency-differences.pdf',R/'figures/naff-paired-frequency-differences.pdf'),('analyze_naff_full10.py',R/'scripts/analyze_naff_full10.py')]
    records=[]
    for name,dest in mapping:
        assert sha(source/name)==expected[name],name
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,dest)
        records.append(dict(source=name,destination=str(dest.relative_to(R)),sha256=sha(dest)))
    (D/'source-provenance.json').write_text(json.dumps(dict(files=records,
        source_manifest_sha256=sha(source/'SHA256SUMS'),
        source_root='/flash/project_465002453/2d5-PRAB-PAPER/analysis/results/naff-full10-20261128',
        note='Selected evidence verified against producer manifest; complete paired/per-particle CSVs and native trajectory records remain on LUMI.'),indent=2)+'\n')


def generate():
    for item in json.loads((D/'source-provenance.json').read_text())['files']:
        assert sha(R/item['destination'])==item['sha256'],item['destination']
    s=json.loads((D/'comparison-summary.json').read_text())
    old=json.loads((R/'data/full10-20261128/comparison-summary.json').read_text())
    assert s['status']=='PASS'and len(s['diagnostics'])==6 and s['sanity']['status']=='PASS'
    assert s['source_head']==old['source_head']and s['binary_sha256']==old['binary_sha256']
    assert s['previous_summary_sha256']==sha(R/'data/full10-20261128/comparison-summary.json')
    with zipfile.ZipFile(D/'dba-nafflib-source.zip')as z:
        for name,h in s['dba_library_sha256'].items():assert hashlib.sha256(z.read(name)).hexdigest()==h,name
    for d in s['diagnostics']:
        assert d['status']=='PASS'and d['final_particles']==d['minimum_particles']==131072
        assert set(d['record_count_histogram'])<={'79','80','81'}and sum(d['record_count_histogram'].values())==131072
        assert not any(v['type']=='exception'for v in d['events'])
    f=pd.read_csv(D/'naff-comparison.csv').sort_values('emittance');rows=[]
    for _,v in f.iterrows():
        oldrow=next(row for row in old['comparison']if row['emittance']==int(v.emittance))
        for mode in ['RF','noRF']:
            for axis in ['x','y']:
                key=mode+'_delta_Q'+axis
                assert abs(v['custom_'+key]-oldrow[key])<1e-12,key
        rows.append('%d & $%.4f$ & $%.4f$ & $\\mathbf{%.4f}$ & $\\approx%.3f$ & $%.4f$ & $\\mathbf{%.4f}$ & $%.0f$ \\\\'%
            (v.emittance,v.paper_delta_Qx,v.custom_RF_delta_Qx,v.RF_delta_Qx,v.paper_delta_Qy_visible_hull_approx,v.custom_RF_delta_Qy,v.RF_delta_Qy,v.RF_wall_s_per_turn))
    (R/'generated/short-naff-comparison.tex').write_text(r'''% Full-run NAFF, no initial discard; generated from checked six-case evidence.
\begin{tabular}{rrrrrrrr}
\toprule
$\epsilon$ & \multicolumn{3}{c}{$\Delta Q_x$} & \multicolumn{3}{c}{$\Delta Q_y$} & RF time \\
\cmidrule(lr){2-4}\cmidrule(lr){5-7}
 & Zhou & Custom & NAFF & Zhou$^\dagger$ & Custom & NAFF & s/turn \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
''')
    rows=[]
    for _,v in f.iterrows():
        rows.append('%d & $%.4f$ & $%.4f$ & $%.4f$ & $%.4f$ \\\\'%
            (v.emittance,v.custom_noRF_delta_Qx,v.noRF_delta_Qx,v.custom_noRF_delta_Qy,v.noRF_delta_Qy))
    (R/'generated/short-naff-norf-comparison.tex').write_text(r'''% No-RF full-run reference, each method's accepted core maximum.
\begin{tabular}{rrrrr}
\toprule
$\epsilon$ & \multicolumn{2}{c}{$\Delta Q_x$} & \multicolumn{2}{c}{$\Delta Q_y$} \\
\cmidrule(lr){2-3}\cmidrule(lr){4-5}
 & Custom & NAFF & Custom & NAFF \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
''')
    p=pd.DataFrame(s['paired_comparison'])
    assert (p.naff_id==p.custom_id).all()
    assert (p.native_window_acceptance_changes==0).all()
    largest=abs(p.difference).max();p95=p.paired_p95_abs.max()
    (R/'generated/short-naff-paired-summary.tex').write_text(
        'All 12 core extrema retain the same particle IDs. Largest change in maximum depression: $%.5f$.\\\\\n'
        'The largest paired 95th-percentile absolute difference is $%.5f$; %d plane--particle acceptance flags change.\n'%
        (largest,p95,int((p.gained+p.lost).sum())))
    (D/'deck-values.json').write_text(json.dumps(dict(status='PASS',analysis_job=s['analysis_job'],window=s['window'],method=s['method'],comparison=s['comparison'],paired_comparison=s['paired_comparison']),indent=2)+'\n')
    print('Verified six NAFF refits and generated primary/method-comparison tables.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--import-results',type=Path);a=p.parse_args()
    if a.import_results:import_results(a.import_results)
    generate()
