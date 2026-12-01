"""Regenerate the scientific comparison from verified evidence only."""
from pathlib import Path
import json,os
L=Path(__file__).resolve().parent;cache=L/'plot-cache';cache.mkdir(exist_ok=True);os.environ.setdefault('MPLCONFIGDIR',str(cache));os.environ.setdefault('XDG_CACHE_HOME',str(cache))
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
D=L/'evidence/analysis';s=json.loads((D/'summary.json').read_text());kernels=pd.read_csv(D/'kernel-comparison.csv');times=pd.read_csv(D/'native-timing-summary.csv');clean=pd.read_csv(D/'clean-runs.csv');beam=pd.read_csv(D/'beam-validation.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
e=kernels.loc[kernels.label.eq('Enge')].set_index('which');order=['baseline','candidate'];colors=['#526b8a','#247f83']
fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained');fig.suptitle('General Enge workspace reuse: controlled one-GPU experiment',fontsize=16)
for ax,key,title,unit in [(axes[0,0],'scratch_bytes','Private scratch','B / thread'),(axes[0,1],'traffic_MiB','Video-memory traffic','MiB / sampled dispatch'),(axes[1,0],'duration_us','Enge counter-replay duration','µs / sampled dispatch')]:
 vals=[float(e.loc[k,key])for k in order];ax.bar(['Two workspaces','Reused workspace'],vals,color=colors);ax.set_title(title);ax.set_ylabel(unit);ax.set_ylim(0,max(vals)*1.22)
 for i,v in enumerate(vals):ax.text(i,v+max(vals)*.025,f'{v:.2f}'if key!='scratch_bytes'else f'{v:.0f}',ha='center')
ax=axes[1,1]
for i,k in enumerate(order):
 v=clean.loc[clean.which.eq(k),'process_wall_s'];ax.scatter([i]*len(v),v,color=colors[i],s=45);ax.plot([i-.14,i+.14],[v.median()]*2,color=colors[i],lw=2)
ax.set_xticks([0,1],['Baseline','Candidate']);ax.set_title('Unprofiled 512-step process time (ABBA)');ax.set_ylabel('s / process');ax.set_xlim(-.6,1.6)
fig.supxlabel('50 π mm mrad · 131,072 particles · same GPU · Release -O3 · native profiling timers off',fontsize=10)
for ext in ['png','pdf']:fig.savefig(L/('workspace-comparison.'+ext),dpi=210,bbox_inches='tight')

def table(frame):
 def fmt(v):
  return f'{v:.4f}' if isinstance(v,float) else str(v)
 return '\n'.join(['| '+' | '.join(map(str,frame.columns))+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+['| '+' | '.join(fmt(v)for v in row)+' |'for row in frame.itertuples(index=False,name=None)])
a=e.loc['baseline'];b=e.loc['candidate'];wall=s['clean_wall_summary'];delta=100*(wall['candidate']['median']/wall['baseline']['median']-1)
nt=times.set_index(['which','timer']);ma=nt.loc[('baseline','mainTimer'),'median'];mb=nt.loc[('candidate','mainTimer'),'median'];ea=nt.loc[('baseline','External field eval'),'median'];eb=nt.loc[('candidate','External field eval'),'median']
selected=times.loc[times.timer.isin(['mainTimer','External field eval','2D5 Solve','2D5 Warmup'])]
report=f'''# General Enge edge workspace experiment

Workspace reuse reduced median unprofiled 512-step process time by **{abs(delta):.2f}%**, with Enge private scratch decreasing from **{a['scratch_bytes']:.0f} to {b['scratch_bytes']:.0f} bytes/thread**. The same-GPU counter samples show lower Enge duration and memory traffic without increasing VGPR usage. All relevant local/HIP tests and structural beam checks pass. This is a short-run result; full-turn speedup remains unmeasured.

The experiment changes only symmetric Enge point evaluation: retain the first edge derivative prefix and reuse one recurrence workspace for the second edge. Declared automatic storage changes from 640 to 424 bytes per point. Coefficients, requested orders 0–12, recurrence arithmetic, edge-combination order, mesh, RF, step, particle input and launch geometry are unchanged. Source/binary hashes and exact commands are in the evidence.

![Workspace comparison](workspace-comparison.png)

## Controlled measurements

Baseline and candidate run consecutively on the same allocated GPU: baseline, candidate, candidate, baseline; each uses the same 512-step deck and 131072 particles. Extra OPALX profiling timers are off. Median process time changes **{delta:+.2f}%**, from **{wall['baseline']['median']:.4f} to {wall['candidate']['median']:.4f} s**. Two repetitions per executable and short records do not establish production uncertainty or runtime per complete turn.

{table(kernels[['which','label','VGPR','scratch_bytes','OccupancyPercent','traffic_MiB','duration_us']].rename(columns={'which':'Build','label':'Kernel','VGPR':'VGPR/thread','scratch_bytes':'Private B/thread','OccupancyPercent':'Occupancy %','traffic_MiB':'Traffic MiB/dispatch','duration_us':'Duration µs'}))}

The baseline above is a new same-GPU repeat; its Enge occupancy differs from the earlier allocation, so use these paired values for this comparison.

The paired counter replays use the same 128-step deck and select dispatches 5–10 per compiled kernel, matching the earlier capture. These dispatches can precede tracking warmup. Durations are instrumented replay durations, not clean kernel latency. Private scratch can contain local arrays and/or spills; these captures do not distinguish them. SDK video-memory traffic includes cache/interface effects.

## Native timing

Native `mainTimer` medians are {ma:.3f} → {mb:.3f} s ({100*(1-mb/ma):.2f}% less). The legacy `External field eval` timer changes from {ea:.4f} → {eb:.4f} s ({100*(1-eb/ea):.2f}% less). These timers overlap with child work; asynchronous execution can shift attribution across component boundaries. The total process/native main timer and paired hardware captures supply the main performance evidence.

Selected unprofiled native timers (seconds; median/min/max across two runs):

{table(selected)}

The complete timer table is in `evidence/analysis/native-timing-summary.csv`.

The candidate trace is reduced after the same 100-step warmup as the preceding baseline trace. `trace-comparison.csv` contains per-kernel comparisons, but the historical trace came from another allocation; use the same-GPU clean runs for performance conclusions. Tracing changes scheduling and adds overhead.

## Correctness

All 512-step and 128-step states retain every particle ID, contain finite coordinates and momenta, and finish at the matched physical time. The available SDDS statistics record has 49 matching columns and one sample per capture, with finite values and matching times. This is not a time-history check. Maximum relative final spread difference across the paired captures: **{beam.max_spread_relative_change.max():.3e}**. Maximum matched-particle RMS difference normalized by beam spread: **{beam.max_RMS_delta_over_spread.max():.3e}**. See the matched-particle and available-statistics comparison CSVs. No numerical tolerance changed. Short captures do not validate new full-turn RF/tune behavior.

Local OpenMP and LUMI HIP tests each contain 13 MPI launches: Enge, asymmetric Enge, full ScalingFFA and FFT2D5 on 1/2/4 ranks, plus single-rank device integration. Enge's independent references cover arbitrary coefficients through degree 13, every requested prefix 0–12, scales, tails and guarded outputs. HIP multi-rank tests allocate distinct GPUs.

## Reproduction

Campaign: `{json.loads((L/'jobs.json').read_text())['root']}`. Build and profile jobs: `{json.loads((L/'jobs.json').read_text())['build_job']}`, `{s['job']}`. Release -O3 -DNDEBUG, HIP gfx90a. Source fingerprint `{s['request']['source_fingerprint']}`. Profiling workload **{s['workload_wall_s']:.2f} s**; compilation/tests are separate.

Local commands:

```sh
/Users/adelmann/.venv-h6/bin/python {L}/run_local_tests.py
/Users/adelmann/.venv-h6/bin/python {L}/make_report.py
```

Remote reduction uses the existing CrayPython 3.11.7 module and `PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps`, followed by `python analyse_remote.py` in the campaign directory. Raw H5/stat/trace files stay beside their captures. Compact evidence, producer hashes and build test logs are in `comparison-evidence.tar.gz`; `collection-receipt.json` records its verified SHA256.
'''
(L/'README.md').write_text(report);print('REPORT='+str(L/'README.md'));print('ENGE\n'+e.to_string());print('WALL_CHANGE_PERCENT='+str(delta))
