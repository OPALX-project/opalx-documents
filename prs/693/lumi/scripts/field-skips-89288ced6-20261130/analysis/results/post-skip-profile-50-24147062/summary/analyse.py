#!/usr/bin/env python3
"""Rank measured post-skip costs; distinguish profiling from clean runtime."""
from pathlib import Path
import hashlib,json,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-post-skip-profile-mpl-local')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/prab-post-skip-profile-cache-local')
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent;jobs=json.loads((ROOT/'jobs.json').read_text());job=jobs['profile_job']
OUT=ROOT/'evidence/analysis/results'/('post-skip-profile-50-%s'%job)
a=json.loads((OUT/'profile-validation.json').read_text());assert a['status']=='PASS' and a['profiling']
turns=a['result']['timing']['nominal_turns'];timers=pd.read_csv(OUT/'all-timers.csv').set_index('timer')
external=float(timers.loc['External field eval','s_per_nominal_turn']);main=float(timers.loc['mainTimer','s_per_nominal_turn'])
assert timers.loc['Ext FFA zero','wall_max_s']==timers.loc['Ext monitor pass','wall_max_s']==0
components={
 'Fringe derivatives':['Ext FFA fringe'],
 'FFA allocation + release':['Ext FFA alloc','Ext FFA release'],
 'Particle frame transforms':['Ext frame to local','Ext frame to bunch'],
 'Other FFA arithmetic':['Ext FFA coordinates','Ext FFA phi copy','Ext FFA field'],
 'Candidate selection':['Ext candidates']}
rows=[]
for name,names in components.items():
 value=float(timers.loc[names,'s_per_nominal_turn'].sum())
 rows.append(dict(component=name,s_per_turn=value,percent_external=100*value/external,percent_main=100*value/main,timers=' + '.join(names)))
costs=pd.DataFrame(rows).sort_values('s_per_turn',ascending=False);costs.to_csv(ROOT/'remaining-costs.csv',index=False)
rank=pd.read_csv(OUT/'ranking/external-cost-ranking.csv');rank['s_per_turn']=rank.wall_max_s/turns;rank['percent_external']=100*rank.s_per_turn/external
rank.to_csv(ROOT/'ranked-costs-per-turn.csv',index=False)
oldpath=ROOT.parent/'prab-external-timers-20261130/lumi-profile/evidence/analysis/results/external-fields-50-24145110/all-timers.csv'
old=pd.read_csv(oldpath).set_index('timer');compare=[]
for name,names in components.items():
 before=float(old.loc[names,'s_per_nominal_turn'].sum());after=float(timers.loc[names,'s_per_nominal_turn'].sum())
 compare.append(dict(component=name,pre_skip_profile_s_per_turn=before,post_skip_profile_s_per_turn=after,change_percent=100*(after/before-1)))
pd.DataFrame(compare).to_csv(ROOT/'profile-comparison.csv',index=False)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
fig,ax=plt.subplots(figsize=(10.6,4.7));colors=['#b55536'if x=='Fringe derivatives'else '#3f7794'if x=='FFA allocation + release'else '#6f8b80'for x in costs.component]
ax.barh(range(len(costs)),costs.s_per_turn,color=colors,height=.60)
ax.set_yticks(range(len(costs)),costs.component);ax.invert_yaxis()
for i,row in enumerate(costs.itertuples()):ax.text(row.s_per_turn+costs.s_per_turn.max()*.025,i,f'{row.s_per_turn:.1f} s/turn  ({row.percent_external:.1f}%)',va='center',fontsize=10)
ax.set_xlim(0,costs.s_per_turn.max()*1.65);ax.set_xlabel('Completed-device wall time [s/nominal turn]')
ax.set_title('Remaining external-field costs after both skips',loc='left',fontweight='bold',pad=14)
fig.suptitle(f'50 π mm mrad · one GPU · job {job}',fontweight='bold',y=.99)
fig.text(.025,.055,f'External: {external:.1f} s/turn; profiled total: {main:.1f} s/turn. Percentages refer to external time. Zero-FFA and monitor timers: 0.',fontsize=8.7)
fig.text(.025,.015,'Bars use disjoint component scopes; inclusive FFA/pass timers are excluded. Profiling adds fences; use the clean run for speedups.',fontsize=8.5)
fig.tight_layout(rect=(0,.10,1,.93))
for ext in ['png','pdf']:fig.savefig(ROOT/('remaining-external-costs.'+ext),dpi=220)
plt.close(fig)
summary=dict(status='PASS',profile_job=job,reference_job=24146147,binary_sha256=a['binary_sha256'],source_fingerprint=a['source_fingerprint'],nominal_turns=turns,macroparticles=131072,profile_main_s_per_turn=main,profile_external_s_per_turn=external,clean_main_s_per_turn=a['reference_timing']['wall_s_per_turn'],profile_to_clean_time_change_percent=100*(main/a['reference_timing']['wall_s_per_turn']-1),components=costs.to_dict('records'),allocation_s_per_turn=float(timers.loc['Ext FFA alloc','s_per_nominal_turn']),release_s_per_turn=float(timers.loc['Ext FFA release','s_per_nominal_turn']),frame_to_local_s_per_turn=float(timers.loc['Ext frame to local','s_per_nominal_turn']),frame_to_bunch_s_per_turn=float(timers.loc['Ext frame to bunch','s_per_nominal_turn']),zero_FFA_s_per_turn=0,monitor_s_per_turn=0,maximum_relative_final_spread_difference=max(abs(r['std_relative_change'])for r in a['matched_particles']),maximum_rms_particle_delta_over_reference_std=max(r['rms_delta_over_reference_std']for r in a['matched_particles']),caveats=a['caveats'])
(ROOT/'cost-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
