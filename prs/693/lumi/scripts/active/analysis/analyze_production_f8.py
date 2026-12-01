#!/usr/bin/env python3
"""Validate the f8ac63538915 production runs and compare maximum accepted KV depression."""
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-production-mpl')
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
import h5py
from analyze_tunes import analyze_case
from tune_analysis import reference_functions
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
request=json.loads((HERE/'production-f8ac63538915-request.json').read_text())
head=request['source_head']
assert head=='f8ac635389152f906f0df022978e6a834e671ba0'
binary=Path(request['candidate']);digest=hashlib.sha256(binary.read_bytes()).hexdigest()
out=HERE/'results'/('production-'+head[:12]);out.mkdir(exist_ok=True)
q0=np.array([3.2331550674403444,2.813216350386136])
functions,p0,independent_orbit=reference_functions()
assert np.max(abs(np.array(independent_orbit['tunes'])-q0))<1e-7
hulls=pd.read_csv(HERE/'data/zhou-fig6-digitized-hulls.csv')
rows=[];infos=[]
for job in request['runs']:
 e=job['emittance'];run=BASE/f'emittance-{e}'/'outputs'/f"prod-{job['job']}"
 assert (run/'COMPLETED').is_file(),str(run)
 assert (run/'source-head.txt').read_text().strip()==head
 assert (run/'binary.sha256').read_text().split()[0]==digest
 assert (run/'build-binary.sha256').read_text().split()[0]==digest
 assert Path((run/'executable-path.txt').read_text().strip()).resolve()==binary.resolve()
 with h5py.File(str(run/'benchmark.h5'),'r') as f:
  g=f[max(f,key=lambda k:int(k.split('#')[-1]))]
  assert len(g['id'])==131072 and len(np.unique(g['id'][:]))==131072
  for key in ['x','y','z','px','py','pz']:assert np.isfinite(g[key][:]).all()
 case=out/f'emittance-{e}';case.mkdir(exist_ok=True);(case/'runs').mkdir(exist_ok=True)
 link=case/'runs/space-charge'
 if not link.is_symlink():link.symlink_to(run)
 with np.load(str(HERE/f'emittance-{e}-source-labels.npz')) as f:
  labels=pd.DataFrame({k:f[k] for k in ['id','source_row','s_initial_m','Jx_over_eps','Jy_over_eps']})
 estimates,info=analyze_case(case,'space-charge',functions,p0,labels)
 assert info['integration_steps']==182825 and info['final_particles']==131072
 assert info['particle_loss_fraction']==0 and info['input_macroparticles']==131072
 assert len(estimates)==131072
 assert min(info['station_crossings'])>=10*131072
 infos.append(dict(emittance=e,job=job['job'],**info))
 core=estimates.loc[abs(estimates.s_initial_m)<.15]
 paper_pic,paper_theory={50:(2.7417,2.7631),70:(2.8825,2.8974),90:(2.9694,2.9719)}[e]
 row=dict(emittance_pi_mm_mrad=e,job=job['job'],core_selection='abs(initial s)<0.15 m',paper_Qx=paper_pic,paper_delta_Qx=paper_pic-3.233,paper_theory_delta_Qx=paper_theory-3.233,wall_s=info['opal_wall_s'],wall_s_per_turn=info['opal_wall_s_per_turn'])
 for a,ref in zip(['x','y'],q0):
  accepted=core.loc[core['valid_'+a],'Q'+a]
  assert len(accepted)>100
  row['accepted_core_'+a]=len(accepted)
  row['Q'+a+'_core_min']=float(accepted.min())
  row['delta_Q'+a+'_maximum_depression']=float(accepted.min()-ref)
 row['delta_Qx_minus_paper']=row['delta_Qx_maximum_depression']-row['paper_delta_Qx']
 rows.append(row)
 slices=[]
 for left,right in zip(np.linspace(-6,6,49)[:-1],np.linspace(-6,6,49)[1:]):
  block=estimates.loc[(estimates.s_initial_m>=left)&(estimates.s_initial_m<right)]
  item=dict(s_left_m=left,s_right_m=right,s_center_m=(left+right)/2)
  for a,ref in zip(['x','y'],q0):
   good=block.loc[block['valid_'+a],'Q'+a];item['n_'+a]=len(good);item['Q'+a+'_min']=good.min();item['delta_Q'+a]=good.min()-ref
  slices.append(item)
 slices=pd.DataFrame(slices);slices.to_csv(case/'max-depression-slices.csv',index=False)
 plt.rcParams.update({'font.family':'DejaVu Serif','font.size':11,'pdf.fonttype':42,'savefig.dpi':300})
 fig,ax=plt.subplots(1,2,figsize=(11.2,4.5),constrained_layout=True)
 ax[0].plot(slices.s_center_m,slices.Qx_min,label='OPALX minimum accepted tune')
 s=np.linspace(-6,6,501)
 ax[0].plot(s,3.233+(paper_theory-3.233)*np.exp(-s*s/(2*1.5**2)),'--',label='Paper theory + assumed Gaussian profile')
 ax[0].plot([0],[paper_pic],'o',label='Paper PIC core')
 ax[0].set(xlabel='Initial longitudinal position s [m]',ylabel='Horizontal tune Qx');ax[0].grid(alpha=.15);ax[0].legend(fontsize=8,frameon=False)
 good=estimates.loc[estimates.valid_x&estimates.valid_y]
 h=ax[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
 ax[1].plot(*q0,marker='o',ls='',mfc='none',mec='blue',mew=1.7,ms=9,label='Bare tune')
 hull=hulls.loc[hulls.emittance==e].sort_values('vertex')[['Qx','Qy']].to_numpy();hull=np.vstack([hull,hull[0]])
 ax[1].plot(hull[:,0],hull[:,1],'--',color='#d0008f',label='Paper hull (approx. digitized)')
 ax[1].set(xlabel='Horizontal tune Qx',ylabel='Vertical tune Qy',title='OPALX KV footprint');ax[1].legend(fontsize=8,frameon=False);fig.colorbar(h,ax=ax[1],label='Particles per bin')
 fig.suptitle(f'{e} pi mm mrad; 10 tracked turns, 8-turn tune fit')
 for ext in ['pdf','png']:fig.savefig(str(case/('paper-comparison.'+ext)))
 plt.close(fig)
pd.DataFrame(rows).to_csv(out/'paper-comparison.csv',index=False)
report=dict(status='PASS',source_head=head,binary_sha256=digest,bare_tunes=q0.tolist(),bare_tune_source='Native merged6292012 COF; same Enge source in f8; checked against independent polar optics',analysis='Maximum depression = minimum accepted per-particle tune minus bare tune; central cohort abs(initial s)<0.15m; slice profiles use 0.25m bins; no median estimator',fit='64 station crossings (8 particle turns) after discarding first16 (2 turns); oriented complex frequency, coherence>0.35, abs(frequency-phase)<0.05; no paper tune search window',paper_vertical='No numerical vertical PIC core value in text; footprint comparison uses approximate digitized Figure6 hull',limitations=['Not a determination of the paper unspecified core estimator','Maximum is sample-size and fit-quality sensitive','Longitudinal self-fields disabled; paper setting unknown','Full-ring763 cells cover bunch with127.9945cells, not bunch-local128cubed','Zero-current optics KV input; not SC matched','Single mesh/timestep does not establish convergence'],comparison=rows,diagnostics=infos)
(out/'comparison-summary.json').write_text(json.dumps(report,indent=2)+'\n')
md='# PR #693 production comparison\n\nSource `'+head+'`; all three production diagnostics passed.\n\n'
md+='Maximum depression uses the minimum accepted particle tune in abs(initial s)<0.15m. Signed shifts are Q-Q0. This analysis choice is ours; the paper does not specify its PIC core extraction statistic. Fits use eight particle turns after the first two.\n\n'
md+=pd.DataFrame(rows)[['emittance_pi_mm_mrad','delta_Qx_maximum_depression','delta_Qy_maximum_depression','paper_delta_Qx','delta_Qx_minus_paper','wall_s_per_turn']].to_csv(index=False)
md+='\nNo numerical vertical PIC core value is reported in the paper text; see footprints for approximate digitized hull comparison. All validation details and limitations are in comparison-summary.json. Native OPALX timing.dat provides runtime. No newly simulated zero-current controls are claimed.\n'
(out/'README.md').write_text(md)
print(json.dumps(report,indent=2),flush=True)
