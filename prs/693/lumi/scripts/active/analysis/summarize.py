#!/usr/bin/env python3
"""Summarize accepted core tune extrema/medians from completed per-particle CSVs."""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cases',type=Path,default=HERE/'cases')
    p.add_argument('--out',type=Path,default=HERE/'results')
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);rows=[]
    for e in [50,70,90]:
        d=pd.read_csv(a.cases/f'emittance-{e}'/'space-charge-tunes.csv')
        summary=json.loads((HERE/f'data/pr693-{e}.json').read_text())
        for axis,q0 in zip(['x','y'],summary['bare_tunes']):
            g=d[d['valid_'+axis] & (d.s_initial_m.abs()<.15)]
            q=g['Q'+axis];assert len(q)>0 and np.isfinite(q).all()
            row=dict(emittance=e,axis=axis,accepted_core=len(q),Q0=q0,Q_min=q.min(),Q_median=q.median(),Q_max=q.max(),delta_Q_min=q.min()-q0,delta_Q_median=q.median()-q0,max_depression=q0-q.min())
            if axis=='x':
                paper=summary['paper'];row.update(paper_Q_PIC=paper['Qx_PIC'],paper_delta_Q_PIC=paper['delta_Qx_PIC'],minimum_shift_minus_paper=(q.min()-q0)-paper['delta_Qx_PIC'])
            rows.append(row)
    frame=pd.DataFrame(rows);frame.to_csv(a.out/'core-tune-summary.csv',index=False)
    (a.out/'core-tune-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(frame.to_string(index=False))
if __name__=='__main__':main()
