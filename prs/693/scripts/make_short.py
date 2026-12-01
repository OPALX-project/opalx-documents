#!/usr/bin/env python3
"""Make the compact OPALX-only deck from the current-build results."""
from pathlib import Path
import json
import pandas as pd
r=Path(__file__).resolve().parents[1];w=pd.read_csv(r/'data/turn-window-summary.csv')
rows=[]
for e in (50,70,90):
 for label in ('after2_first4','after2_first6','after2_full8'):
  x=w[(w.emittance_pi_mm_mrad==e)&(w.window==label)&(w.axis=='x')].iloc[0]
  y=w[(w.emittance_pi_mm_mrad==e)&(w.window==label)&(w.axis=='y')].iloc[0]
  cells=[str(e),str(int(x.fit_turns))]+['{:.6f}'.format(v) for v in (x.median_Q,y.median_Q,x.median_delta_Q,y.median_delta_Q)]
  rows.append(' & '.join(cells)+r' \\')
(r/'generated/short-windows.tex').write_text(r'''\begin{tabular}{rrrrrr}
\toprule
$\epsilon$ & Fit turns & $\widetilde Q_x$ & $\widetilde Q_y$ & $\widetilde{\Delta Q_x}$ & $\widetilde{\Delta Q_y}$ \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
''')
rows=[]
for e in (50,70,90):
 s=json.loads((r/('data/pr693-{}.json'.format(e))).read_text());p=s['paper'];q=s['core']['x']['core_shift_from_bare']['median']
 pic=p['delta_Qx_PIC'];theory=p['delta_Qx_theory'];diff=q-pic;shortfall=100*(1-abs(q)/abs(pic))
 rows.append('{} & {:.6f} & {:.6f} & {:+.6f} & {:.1f}\\% \\\\'.format(e,pic,theory,diff,shortfall))
(r/'generated/short-paper.tex').write_text(r'''\begin{tabular}{rrrrr}
\toprule
$\epsilon$ & Paper PIC $\Delta Q_x$ & Paper theory $\Delta Q_x$ & OPALX $-$ PIC & Smaller magnitude \\
\midrule
'''+ '\n'.join(rows)+r'''
\bottomrule
\end{tabular}
''')
print('Generated compact tables from current OPALX data only')
