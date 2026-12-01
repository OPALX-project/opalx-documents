"""Generate DBA comparison tables/figures and optional runnable scan inputs."""
from pathlib import Path
import json,shutil,zipfile,hashlib,os
HERE=Path(__file__).resolve().parent;OUT=HERE/'tune-validation'
os.environ.setdefault('MPLCONFIGDIR',str(HERE/'.cache/matplotlib'))
os.environ.setdefault('XDG_CACHE_HOME',str(HERE/'.cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path('/Users/adelmann/git/rings/match-test');NOTES=ROOT/'notes';PACK=HERE/'manual-package'
rows=json.loads((OUT/'comparison.json').read_text());ref=pd.read_csv(OUT/'reference-2p5mm.csv').set_index('current_A')
summary=json.loads((OUT/'summary.json').read_text())
lines=[]
for current in (0,100,1000,5000,10000):
 pair=[]
 for ns in (16,32):
  row=next(r for r in rows if r['current_A']==current and r['ns']==ns and r['ranks']==1)
  pair.append(f"{row['Qx']:.9f}, {row['Qy']:.9f}" if row['status']=='converged' else 'iteration rejected')
 lines.append(f"{current:g} & {ref.loc[current,'Qx']:.9f}, {ref.loc[current,'Qy']:.9f} & "+' & '.join(pair)+r' \\')
(NOTES/'tables/dba-tunes.tex').write_text(r'''\begin{table}[H]
\centering\small
\begin{tabular}{rrrr}
\toprule
$I$ [A] & Reference $(Q_x,Q_y)$ & OPALX NS=16 & OPALX NS=32 \\
\midrule
'''+ '\n'.join(lines)+r'''
\bottomrule
\end{tabular}
\caption{DBA coasting-KV particle tunes at prescribed current. The independent
reference integrates the analytic KV envelope equations. OPALX solves the
self-consistent covariance using the full ring. One- and two-rank results are
identical. Integer branches are anchored to the zero-current COF and continued
through successful current samples. Rejected iterations publish no MATCH result.}
\label{tab:dba-tunes}
\end{table}
''')
fine=next(r for r in rows if r['current_A']==1000 and r['ns']==32 and r['ranks']==1)
coarse=next(r for r in rows if r['current_A']==1000 and r['ns']==16 and r['ranks']==1)
def scientific(value):
 mantissa,exponent=f'{value:.2e}'.split('e')
 return mantissa+r'\times10^{'+str(int(exponent))+'}'
(NOTES/'tables/dba-tune-accuracy.tex').write_text(
 f"At 1,000 A and NS=32, OPALX gives $Q_x={fine['Qx']:.10f}$ and $Q_y={fine['Qy']:.10f}$, "
 f"with tune-depression ratios $\\eta_x={fine['eta_x']:.8f}$ and $\\eta_y={fine['eta_y']:.8f}$. "
 f"The absolute tune errors are ${scientific(abs(fine['error_Qx']))}$ and ${scientific(abs(fine['error_Qy']))}$, "
 f"respectively, reduced by factors {abs(coarse['error_Qx']/fine['error_Qx']):.3f} and {abs(coarse['error_Qy']/fine['error_Qy']):.3f} "
 "relative to NS=16. These are map-tune comparisons, not frequencies measured from particle tracking.\n")
plt.rcParams.update({'font.family':'serif','font.size':10,'pdf.fonttype':42,'ps.fonttype':42})
fig,axes=plt.subplots(2,1,figsize=(7.6,4.8),sharex=True,layout='constrained',height_ratios=[2,1])
colors=['#16679a','#a94225'];markers={16:'o',32:'x'}
for p,color in zip(('x','y'),colors):
 axes[0].plot(ref.index/1000,ref['eta_'+p],color=color,label=f'KV reference, {p}')
 for ns in (16,32):
  successful=sorted([r for r in rows if r['ranks']==1 and r['ns']==ns and r['status']=='converged'],key=lambda r:r['current_A'])
  axes[0].plot([r['current_A']/1000 for r in successful],[r['eta_'+p] for r in successful],linestyle='none',marker=markers[ns],markersize=6,color=color,fillstyle='none',label=f'OPALX {p}, NS={ns}')
axes[0].set(ylabel=r'Tune ratio $Q(I)/Q(0)$',ylim=(.2,1.05));axes[0].legend(ncol=3,fontsize=8,loc='lower left')
axes[0].annotate('MATCH iterations reject at 5 and 10 kA',xy=(5,.97),xytext=(3,.86),fontsize=8,arrowprops={'arrowstyle':'->','color':'#555555'})
axes[1].plot(ref.index/1000,ref.envelope_radius_cell,color='#434343')
axes[1].axhline(1,color='#999999',linewidth=.7,linestyle='--');axes[1].set(xlabel='Prescribed coasting current [kA]',ylabel=r'Envelope $\rho_{\rm cell}$',ylim=(.997,1.045),xlim=(0,10))
for ax in axes:ax.grid(alpha=.2)
fig.savefig(NOTES/'figures/dba-kv-tune-depression.pdf');plt.close(fig)
source=ROOT/'dba/kv-tune-scan';source.mkdir(exist_ok=True)
for row in rows:
 if row['ranks']!=1:continue
 name=f"current-{row['current_A']:05d}A-ns{row['ns']}.in"
 tested=(Path(row['directory'])/'scan.in').read_text();body=tested[tested.index('OPTION,'):]
 header=f"// Supplementary DBA COF/MATCH tune scan; CURRENT={row['current_A']} A, NS={row['ns']}.\n// No particle tracking. High-current iteration rejections are retained.\n"
 (source/name).write_text(header+body)
manifest={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(source.glob('*.in'))};assert len(manifest)==10
(OUT/'scan-inputs-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(PACK/'dba-kv-tune-scan.zip','w',zipfile.ZIP_DEFLATED)as z:
 for f in sorted(source.glob('*.in')):z.write(f,'dba-kv-tune-scan/'+f.name)
 z.write(OUT/'scan-inputs-sha256.json','scan-inputs-sha256.json')
for name in ('comparison.csv','summary.json','reference-2p5mm.csv'):
 shutil.copy2(OUT/name,PACK/('dba-kv-'+name))
(PACK/'reference').mkdir(exist_ok=True)
shutil.copy2(HERE.parent/'dba-kv-tune-depression/kv_reference.cpp',PACK/'reference/kv_reference.cpp')
(PACK/'reference/reproduce.txt').write_text('''Independent historical DBA coasting-KV reference, unchanged source.
Rebuild and run from this reference directory:
clang++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror kv_reference.cpp -o kv_reference
./kv_reference 0.005 reference-5mm
./kv_reference 0.0025 reference-2p5mm
The program checks analytic hard-edge optics, the round-beam closed form,
weak-current slopes, periodicity, phase integrals and variational symplecticity.
It uses RMS geometric emittances and does not link OPALX.
Native scan inputs are in the separate dba-kv-tune-scan.zip archive;
each input recomputes COF and MATCH, with no particle tracking.
Use the normal OPALX MPI launcher from a clean directory.
The 5,000 and 10,000 A native MATCH outer iterations reject in this configuration.
Full-ring tunes are reconstructed on the branch connected to bare COF for
converged scan points; general finite-current winding is not implemented here.
''')
print('Generated DBA tune tables, figure and ten supplementary scan inputs.')
