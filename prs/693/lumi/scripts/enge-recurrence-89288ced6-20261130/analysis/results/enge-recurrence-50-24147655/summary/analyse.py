#!/usr/bin/env python3
"""Compare two completed-device profiles; no claim of unprofiled speedup."""
from pathlib import Path
import json,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-enge-recurrence-mpl-local')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/prab-enge-recurrence-cache-local')
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;jobs=json.loads((R/'jobs.json').read_text());job=jobs['profile_job']
E=R/'evidence/analysis/results'/('enge-recurrence-50-%s'%job)
a=json.loads((E/'profile-validation.json').read_text());assert a['status']=='PASS'and a['profiling']
old=json.loads((E/'reference/profile-validation.json').read_text());assert old['profiling']and old['status']=='PASS'
newtimers=pd.read_csv(E/'all-timers.csv').set_index('timer')
turns=a['result']['timing']['nominal_turns'];assert turns==old['result']['timing']['nominal_turns']
oldtimers=old['result']['timing']['timers']
components={'Fringe derivatives':['Ext FFA fringe'],'Allocation + release':['Ext FFA alloc','Ext FFA release'],'Frame transforms':['Ext frame to local','Ext frame to bunch'],'Other FFA arithmetic':['Ext FFA coordinates','Ext FFA phi copy','Ext FFA field'],'Candidate selection':['Ext candidates']}
rows=[]
for label,names in components.items():
 before=sum(oldtimers[n]['wall_max_s']/turns for n in names);after=float(newtimers.loc[names,'s_per_nominal_turn'].sum())
 rows.append(dict(component=label,baseline_s_per_turn=before,recurrence_s_per_turn=after,time_change_percent=100*(after/before-1),speedup=before/after if after else None))
cost=pd.DataFrame(rows);cost.to_csv(R/'cost-comparison.csv',index=False)
t=pd.read_csv(E/'timing-comparison.csv').set_index('timer');main=t.loc['mainTimer'];external=t.loc['External field eval'];fringe=t.loc['Ext FFA fringe']
particles=pd.read_csv(E/'matched-particle-comparison.csv');stats=pd.read_csv(E/'statistics-comparison.csv')
plt.rcParams.update({'font.size':9.5,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4.7),gridspec_kw={'width_ratios':[.95,1.25]})
labels=['Table baseline','General recurrence'];values=[main.baseline_profile_s_per_turn,main.profile_s_per_turn]
ax.barh([0,1],values,color=['#778590','#20786b'],height=.55)
for i,v in enumerate(values):ax.text(v+max(values)*.02,i,f'{v:.1f} s/turn',va='center')
ax.set_yticks([0,1],labels);ax.invert_yaxis();ax.set_xlim(0,max(values)*1.30);ax.set_xlabel('Native mainTimer [s/nominal turn]')
ax.set_title('Total runtime with profiling enabled',loc='left',fontweight='bold')
ax.text(.03,.1,f'{main.speedup:.2f}× profile speedup\n{-main.time_change_percent:.1f}% less profile time',transform=ax.transAxes,bbox=dict(boxstyle='round,pad=.5',facecolor='#eff5f3',edgecolor='#cadcd6'))
for i,q in enumerate(cost.itertuples()):
 bx.barh(i-.17,q.baseline_s_per_turn,height=.30,color='#778590',label='Table baseline'if i==0 else None)
 bx.barh(i+.17,q.recurrence_s_per_turn,height=.30,color='#20786b',label='General recurrence'if i==0 else None)
 for delta,v in [(-.17,q.baseline_s_per_turn),(.17,q.recurrence_s_per_turn)]:bx.text(v+cost.baseline_s_per_turn.max()*.02,i+delta,f'{v:.1f}',va='center',fontsize=8.5)
bx.set_yticks(range(len(cost)),cost.component);bx.invert_yaxis();bx.set_xlim(0,max(cost.baseline_s_per_turn.max(),cost.recurrence_s_per_turn.max())*1.28)
bx.set_xlabel('Completed-device wall time [s/nominal turn]');bx.set_title('Disjoint external-field component scopes',loc='left',fontweight='bold')
bx.legend(frameon=False,loc='lower right',fontsize=8.5)
fig.suptitle('General Enge recurrence · 50 π mm mrad · one GPU',fontweight='bold',fontsize=13)
fig.text(.025,.02,'Identical inputs, 131,072 particles, 22,854 steps / 1.250048 turns. Profiling adds fences; results include single-run/node variation.',fontsize=8.5)
fig.tight_layout(rect=(0,.05,1,.93),w_pad=2.2)
for ext in ['png','pdf']:fig.savefig(R/('recurrence-comparison.'+ext),dpi=220)
plt.close(fig)
summary=dict(status='PASS',build_job=jobs['build_job'],profile_job=job,reference_job=24147062,source_fingerprint=a['source_fingerprint'],binary_sha256=a['binary_sha256'],macroparticles=131072,nominal_turns=turns,baseline_profile_main_s_per_turn=float(main.baseline_profile_s_per_turn),recurrence_profile_main_s_per_turn=float(main.profile_s_per_turn),profile_main_speedup=float(main.speedup),profile_time_reduction_percent=float(-main.time_change_percent),baseline_profile_external_s_per_turn=float(external.baseline_profile_s_per_turn),recurrence_profile_external_s_per_turn=float(external.profile_s_per_turn),baseline_fringe_s_per_turn=float(fringe.baseline_profile_s_per_turn),recurrence_fringe_s_per_turn=float(fringe.profile_s_per_turn),fringe_speedup=float(fringe.speedup),components=rows,maximum_relative_final_spread_difference=float(particles.std_relative_change.abs().max()),maximum_rms_particle_delta_over_reference_std=float(particles.rms_delta_over_reference_std.max()),statistics_columns=len(stats),statistics_samples_per_column=int(stats.samples.iloc[0]),maximum_emittance_history_difference_over_reference_max=float(stats[stats.metric.str.startswith('emit_')].max_abs_delta_over_baseline_max.max()),caveats=a['caveats'])
(R/'comparison-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
