#!/usr/bin/env python3
"""Rank completed tracker/Poisson scopes; preserve parent containment explicitly."""
from pathlib import Path
import hashlib,json,os,re
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-whole-profile-mpl')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/prab-whole-profile-cache')
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;E=R/'evidence';jobs=json.loads((R/'jobs.json').read_text());reports={};frames={}
for kind in ['profile','clean']:
 job=jobs[kind+'_job'];result=E/('analysis/results/whole-profile-50-%s'%job)
 d=json.loads((result/'profile-validation.json').read_text());assert d['status']=='PASS'
 assert d['profiling']==(kind=='profile')
 df=pd.read_csv(result/'all-timers.csv').set_index('timer')
 run=E/('emittance-50/outputs/smok-%s'%job)
 counts={name.strip().rstrip('.'):int(n)for name,n in re.findall(r'^Timings> (.+?)\s+Count =\s+(\d+)\s*$',(run/'run.log').read_text(),re.M)}
 df['calls']=[counts[n]for n in df.index]
 df['percent_main']=100*df.s_per_nominal_turn/df.loc['mainTimer','s_per_nominal_turn']
 df.to_csv(R/(kind+'-all-timers.csv'));reports[kind]=d;frames[kind]=df
p=frames['profile'];turns=reports['profile']['result']['timing']['nominal_turns']
def sec(*names):return float(p.loc[list(names),'s_per_nominal_turn'].sum())
main=sec('mainTimer');step=sec('Trk step');loop=sec('Trk loop')
phases={'Space charge (with setup)':'Trk space charge','External fields':'Trk external','Apertures':'Trk apertures','Native probe observation':'Trk probes','Probe file saving':'Trk probe save','Reference + frame update':'Trk reference','Statistics + logging':'Trk output','First drift':'Trk transport 1','Kick + second drift':'Trk transport 2','Step control/emission':'Trk control','Spin first half':'Trk spin','Global processes':'Trk processes','Outliers/losses':'Trk losses','End-step bookkeeping':'Trk end step','Boundary preparation':'Trk boundary'}
phase=pd.DataFrame([dict(component=k,timer=n,s_per_turn=sec(n),calls=int(p.loc[n,'calls']),percent_main=100*sec(n)/main)for k,n in phases.items()])
residual=step-float(phase.s_per_turn.sum());assert residual>=-.2,'Step children exceed parent beyond printed rounding'
phase=pd.concat([phase,pd.DataFrame([dict(component='Step transitions / residual',timer='DERIVED',s_per_turn=residual,calls=22854,percent_main=100*residual/main)])],ignore_index=True).sort_values('s_per_turn',ascending=False)
phase.to_csv(R/'step-phase-ranking.csv',index=False)
poisson_names={'FFT forward + inverse':['2D5 FFT Rho','2D5 FFT Back'],'Physical tail planning':['Plan tail'],'Full-capacity planning':['Plan full'],'First electric-grid clear':['Psn reset'],'Second electric-grid clear':['Psn batch reset'],'Occupancy flags allocation/reset':['Psn flags'],'Occupancy scan':['Psn occupancy'],'Occupancy host copy':['Psn host copy'],'Occupied-slice host selection':['Psn select'],'Occupied-slice upload':['Psn slice upload'],'Green spectrum copy':['Psn Green copy'],'Source packing':['2D5 Pack'],'Green multiplication':['2D5 Convolution'],'Field extraction':['2D5 Field'],'Field ghost update':['Psn ghosts']}
# Plan full and Psn batch/Green/upload include one zero-source warmup. Keep
# their exact reported values visible, with cross-scope labels, not an exact partition.
poisson=pd.DataFrame([dict(component=k,timers=' + '.join(names),s_per_turn=sec(*names),scope='Includes warmup'if names[0]in ['Plan full','Psn batch reset','Psn slice upload','Psn Green copy']else'Physical solves')for k,names in poisson_names.items()]).sort_values('s_per_turn',ascending=False)
poisson.to_csv(R/'poisson-cost-ranking.csv',index=False)
details=p.loc[[n for n in p.index if n.startswith(('Apt ','Ref ','Out ','Probe '))]].copy()
details.to_csv(R/'tracker-detail-ranking.csv')

log=(E/('emittance-50/outputs/smok-%s/run.log'%jobs['profile_job'])).read_text()
hist=pd.DataFrame([dict(batch_count=int(n),calls=int(c),plan_misses=int(m))for n,c,m in re.findall(r'Tracking profile batch count=(\d+) calls=(\d+) plan_misses=(\d+)',log)])
assert not hist.empty;hist.to_csv(R/'batch-plan-histogram.csv',index=False)
assert int(p.loc['Trk step','calls'])==22854
assert int(p.loc['Probe kernel','calls'])==10*(22854+2)  # Eight tune + two RF-gap observers, setup + segment refresh.
assert int(hist.plan_misses.sum())==int(p.loc['Plan full','calls']+p.loc['Plan tail','calls'])
assert int(p.loc['Plan initial','calls'])==1 and int(p.loc['Plan buffers','calls'])==1
# Here the single full-plan construction occurs in the forced full-capacity warmup.
assert int(p.loc['Plan full','calls'])==1

beam={}
for kind in reports:
 result=E/('analysis/results/whole-profile-50-%s'%jobs[kind+'_job'])
 matched=pd.read_csv(result/'matched-particle-comparison.csv');stats=pd.read_csv(result/'statistics-comparison.csv')
 beam[kind]=dict(max_relative_final_spread_delta=float(matched.std_relative_change.abs().max()),max_rms_matched_particle_delta_over_width=float(matched.rms_delta_over_reference_std.max()),max_emittance_history_delta_over_baseline_max=float(stats[stats.metric.str.startswith('emit_')].max_abs_delta_over_baseline_max.max()),retained=131072)
summary=dict(status='PASS',native_probe_planes=10,tune_probe_planes=8,rf_gap_probe_planes=2,probe_observations=int(p.loc['Probe kernel','calls']),baseline_profile_main_s_per_turn=float(reports['profile']['reference_timing']['wall_s_per_turn']),jobs=jobs,macroparticles=131072,nominal_turns=turns,profile_main_s_per_turn=main,clean_main_s_per_turn=float(frames['clean'].loc['mainTimer','s_per_nominal_turn']),profile_step_s_per_turn=step,profile_loop_s_per_turn=loop,step_phase_sum_s_per_turn=float(phase[phase.timer!='DERIVED'].s_per_turn.sum()),step_unassigned_s_per_turn=residual,setup_s_per_turn=sec('Trk setup'),final_s_per_turn=sec('Trk final'),main_outside_tracker_s_per_turn=main-sec('Trk setup','Trk loop','Trk final'),poisson_s_per_turn=sec('2D5 Poisson'),tail_plan_s_per_turn=sec('Plan tail'),tail_plan_calls=int(p.loc['Plan tail','calls']),full_plan_calls=int(p.loc['Plan full','calls']),batch_histogram=hist.to_dict('records'),beam=beam,source_fingerprint=reports['profile']['source_fingerprint'],binary_sha256=reports['profile']['binary_sha256'],notes=['Additional completed-work fences and node variation affect timings; this is profiling, not an optimization speedup.','Poisson cross-scope entries include warmup; do not sum them as an exact physical-solve partition.','One pre-existing scalar PROBE test fails off/on; unchanged baseline-identical test/header; only that test filtered, remaining 13 probe tests and native CLI checks pass.'])
(R/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')

plt.rcParams.update({'font.size':9.5,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(13.4,7.8))
for ax,data,title in [(axes[0],phase[phase.s_per_turn>.15],'Completed tracker phases'),(axes[1],poisson[poisson.s_per_turn>.15],'Poisson costs (see scope notes)')]:
 labels=list(data.component);vals=list(data.s_per_turn)
 colors=['#aeb4bb'if'derived'in s.lower()or'residual'in s.lower()else'#277e8e'for s in labels]
 ax.barh(range(len(vals)),vals,color=colors,height=.68)
 ax.set_yticks(range(len(vals)),labels);ax.invert_yaxis();mx=max(vals)
 for i,v in enumerate(vals):ax.text(v+mx*.02,i,f'{v:.2f}',va='center',fontsize=8.5)
 ax.set_xlim(0,mx*1.20);ax.set_xlabel('Wall time [s / nominal turn]');ax.set_title(title,loc='left',fontweight='bold')
fig.suptitle('Whole-tracker profile · 50 π mm mrad · one GPU',fontweight='bold',fontsize=13)
fig.text(.025,.045,f'Profile {main:.1f} s/turn; unprofiled companion {summary["clean_main_s_per_turn"]:.1f} s/turn. Same executable and inputs; 131,072 particles.',fontsize=9)
fig.text(.025,.020,'Profiling adds fences. Right-hand full-plan, batch-reset, upload and Green-copy totals include the initial zero-source warmup.',fontsize=8.5)
fig.tight_layout(rect=(0,.075,1,.95),w_pad=2)
for ext in ['png','pdf']:fig.savefig(R/('whole-profile.'+ext),dpi=210)
plt.close(fig)
print(phase.to_string(index=False));print(poisson.to_string(index=False));print(json.dumps(summary,indent=2))
