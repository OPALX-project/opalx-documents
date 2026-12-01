#!/usr/bin/env python3
"""Plot unprofiled runtime and final beam-spread differences from validated evidence."""
from pathlib import Path
import json,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-field-skips-mpl-local')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/prab-field-skips-cache-local')
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent;jobs=json.loads((ROOT/'jobs.json').read_text())
OUT=ROOT/'evidence/analysis/results'/('field-skips-50-%s'%jobs['run_job'])
report=json.loads((OUT/'skip-validation.json').read_text());assert report['status']=='PASS'and not report['profiling']
timing=pd.read_csv(OUT/'timing-comparison.csv').set_index('timer')
row=timing.loc['mainTimer'];old=row.baseline_s_per_turn;new=row.skips_s_per_turn
particles=pd.read_csv(OUT/'matched-particle-comparison.csv')
stats=pd.read_csv(OUT/'statistics-comparison.csv')
beam=pd.read_csv(OUT/'beam-comparison.csv')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
    'pdf.fonttype':42,'ps.fonttype':42,'savefig.dpi':220})
fig,(ax,bx)=plt.subplots(1,2,figsize=(11.3,4.5),gridspec_kw={'width_ratios':[1,1.15]})
ax.barh([0,1],[old,new],color=['#738293','#20786b'],height=.55)
for i,value in enumerate([old,new]):ax.text(value+.018*old,i,'%.1f s/turn'%value,va='center')
ax.set_yticks([0,1],['Clean baseline','Both skips']);ax.invert_yaxis();ax.set_xlim(0,max(old,new)*1.32)
ax.set_xlabel('Native mainTimer / nominal turn [s]')
ax.set_title('One GPU / one MPI rank; profiling disabled',loc='left',fontweight='bold',fontsize=10.5)
ax.text(.03,.12,'%.2f× speedup\n%.1f%% less wall time'%(old/new,100*(1-new/old)),transform=ax.transAxes,
        bbox=dict(boxstyle='round,pad=.5',facecolor='#eff5f3',edgecolor='#cadcd6'))
bx.bar(range(len(particles)),particles.std_relative_change,color='#405f98',width=.6)
bx.axhline(0,color='#333333',linewidth=.7)
bx.set_xticks(range(len(particles)),particles.coordinate)
bx.set_ylabel(r'$(\sigma_{\rm skips}-\sigma_{\rm baseline})/\sigma_{\rm baseline}$')
bx.ticklabel_format(axis='y',style='sci',scilimits=(0,0))
bx.set_title('Final coordinate spreads: relative change',loc='left',fontweight='bold',fontsize=10.5)
fig.suptitle('Zero-field arithmetic and monitor-free pass skips: 50 π mm mrad',fontweight='bold',fontsize=13)
fig.text(.06,.018,'Same 131,072 particles, 22,854 steps / 1.250048 turns, mesh and RF inputs; one run per executable. RF/retention/longitudinal gates passed.',fontsize=8)
fig.tight_layout(rect=(0,.05,1,.92),w_pad=2)
for ext in ['png','pdf']:fig.savefig(ROOT/('skip-comparison.'+ext))
plt.close(fig)
summary=dict(status='PASS',build_job=jobs['build_job'],run_job=jobs['run_job'],reference_job=24140990,
    profiling=False,macroparticles=131072,nominal_turns=report['result']['timing']['nominal_turns'],
    baseline_s_per_turn=float(old),skips_s_per_turn=float(new),speedup=float(old/new),
    time_reduction_percent=float(100*(1-new/old)),
    maximum_relative_final_spread_difference=float(particles.std_relative_change.abs().max()),
    maximum_rms_particle_delta_over_reference_std=float(particles.rms_delta_over_reference_std.max()),
    statistics_columns=len(stats),statistics_samples_per_column=int(stats.samples.iloc[0]),
    native_timer_caveat='MainTimer includes startup. Legacy external timer can shift asynchronous attribution after skips.',
    interpretation='Unprofiled single-case measurement versus prior clean one-GPU baseline; no repeated-run confidence interval.')
(ROOT/'comparison-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
