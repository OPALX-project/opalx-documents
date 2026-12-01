"""Regenerate timing/beam comparison figures from verified short-run evidence."""
from pathlib import Path
import os,json
R=Path(__file__).resolve().parent;cache=R/'plot-cache';cache.mkdir(exist_ok=True);os.environ.setdefault('MPLCONFIGDIR',str(cache));os.environ.setdefault('XDG_CACHE_HOME',str(cache))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
D=R/'evidence/analysis/results';s=json.loads((D/'summary.json').read_text());assert s['status']=='PASS';cost=pd.read_csv(D/'timing-comparison.csv').set_index('timer');devices=pd.read_csv(D/'device-preflight.csv');long=pd.read_csv(D/'longitudinal-and-first-gap.csv');beam=pd.read_csv(D/'beam-validation.csv')
order=['original-ipc0','shared-ipc0','shared-ipc1'];labels=['Original\nIPC off','Shared\nIPC off','Shared\nIPC on'];colors=['#777d85','#526b8a','#247f83'];main=cost.loc['mainTimer',order];rate=devices.groupby('variant').MPI_one_direction_GB_s.first().reindex(order)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'ps.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(1,3,figsize=(13.5,4.4),layout='constrained');fig.suptitle('PRAB 50 π mm mrad: paired GPU visibility and IPC controls',fontsize=15)
ax[0].bar(labels,main,color=colors);ax[0].set(ylabel='Native mainTimer [s]',title='4,096-step lattice: no clear speedup',ylim=(0,115))
for i,v in enumerate(main):ax[0].text(i,v+2,f'{v:.2f}',ha='center')
names=['2D5 Rho Halo','2D5 E Halo','2D5 Migration','TIntegration2'];y=np.arange(4);a=cost.loc[names,'shared-ipc0'];b=cost.loc[names,'shared-ipc1'];ax[1].barh(y-.17,a,height=.34,color=colors[1],label='Shared, IPC off');ax[1].barh(y+.17,b,height=.34,color=colors[2],label='Shared, IPC on');ax[1].set_yticks(y,['Charge halo','Field halo','Migration + projection','Kick/drift + barriers']);ax[1].invert_yaxis();ax[1].set(xlabel='Separate native rank maxima [s]',title='Component changes offset each other');ax[1].legend(loc='upper right',fontsize=8,frameon=False)
ax[2].bar(labels,rate,color=colors);ax[2].set(ylabel='Per-direction MPI rate [GB/s]',title='2 MiB GPU-buffer exchange preflight',ylim=(0,float(rate.max())*1.2))
for i,v in enumerate(rate):ax[2].text(i,v+1,f'{v:.2f}',ha='center')
fig.supxlabel('Same two physical GPUs · 131,072 particles · identical binary/input physics · one capture per variant · native timers overlap',fontsize=9)
for ext in ['png','pdf']:fig.savefig(R/('ipc-timing-comparison.'+ext),dpi=210,bbox_inches='tight')
plt.close(fig)
with np.load(D/'station1-longitudinal-histograms.npz')as h:
 fig,axes=plt.subplots(1,3,figsize=(11.5,4.1),layout='constrained');vmax=max(float(h[k].max())for k in order)
 for i,(key,label)in enumerate(zip(order,labels)):
  im=axes[i].imshow(np.ma.masked_less(h[key].T,1),origin='lower',extent=(-6.2,6.2,-2.5,2.5),aspect='auto',norm=LogNorm(1,vmax),cmap='viridis');m=long.loc[long.variant.eq(key)].iloc[0];axes[i].set(xlabel='s at first station-1 crossing [m]',ylabel='ΔE [MeV]',title=label.replace('\n',', '));axes[i].set_title(label.replace('\n',', ')+f'\nσs={m.sigma_s_m:.6f} m, σE={m.sigma_E_MeV:.6f} MeV',fontsize=9)
 fig.colorbar(im,ax=list(axes),label='Particles per bin');fig.suptitle('Longitudinal phase space: all 131,072 particles at the same station',fontsize=13)
 for ext in ['png','pdf']:fig.savefig(R/('ipc-longitudinal-comparison.'+ext),dpi=210,bbox_inches='tight')
 plt.close(fig)

def table(f):
 def fmt(v):return f'{v:.6f}'if isinstance(v,(float,np.floating))else str(v)
 return '\n'.join(['| '+' | '.join(f.columns)+' |','| '+' | '.join(['---']*len(f.columns))+' |']+['| '+' | '.join(fmt(v)for v in row)+' |'for row in f.itertuples(index=False,name=None)])
controls=pd.DataFrame(dict(Launch=labels,mainTimer_s=main.to_numpy(),MPI_GB_s=rate.to_numpy()));controls.Launch=controls.Launch.str.replace('\n',', ');controls.to_csv(R/'control-summary.csv',index=False);main_delta=float(cost.loc['mainTimer','IPC_change_percent']);total_delta=float(cost.loc['mainTimer','total_change_percent'])
selected=cost.loc[['2D5 Solve','2D5 Rho Halo','2D5 E Halo','2D5 Migration','TIntegration2'],order+['IPC_change_percent']].reset_index();spread=float(beam.max_spread_relative_change.max());rms=float(beam.max_rms_delta_over_spread.max())
text=f'''# Short two-GPU IPC and visibility comparison

All three launch/beam checks pass. **There is no clear application speedup in this short trial.** Shared-visibility IPC on changes native mainTimer by **{main_delta:+.3f}%** versus shared-visibility IPC off, and **{total_delta:+.3f}%** versus the original launch. The isolated GPU-buffer MPI exchange improves strongly, so correct visibility and functioning IPC do not by themselves establish a lattice runtime gain.

{table(controls)}

![Native timing and transfer comparison](ipc-timing-comparison.png)

## Controlled setup

Same physical GPUs PCI0000:c6:00.0 and0000:de:00.0 on nid005087, two MPI ranks, same7CPU/rank request,131072 particles, Release-O3 HIPgfx90a executable SHA `{s['binary_sha256']}`. Binary/source fingerprint matches the existing two-GPU ten-turn baseline, before the later Enge workspace change. Same lattice, particles,20ps step,128×128×763 full-ring grid,batch128,MAX_Y_POWER5,two60kV gaps and0.6MeV initial rms spread. Only requested duration is shortened from182825 to4096 steps, or{s['nominal_turns']:.6f} nominal turn. All three decks/metadata are identical to each other. Native extra profiling timers are off; Kokkos prints its device configuration once at startup in all variants.

- Original: `--gpus-per-task=1 --gpu-bind=map_gpu:0,1 --gres-flags=allow-task-sharing`, IPC off. Each rank sees one selected GPU, numbered0 in its runtime.
- Shared visibility, IPC off: omit per-task GPU restriction, use `--gpus-per-node=2 --gpu-bind=none --gres-flags=allow-task-sharing`; both ranks see the same two job GPUs. Set `KOKKOS_DEVICE_ID=$SLURM_LOCALID`, and clear HIP/CUDA visibility overrides while preserving Slurm's job-scoped ROCR_VISIBLE_DEVICES=0,1.
- Shared visibility, IPC on: identical shared launch, changing only `MPICH_GPU_IPC_ENABLED=0` to1. `MPICH_GPU_SUPPORT_ENABLED=1` in all modes. Other MPI settings and CPU binding remain fixed.

Preflight confirms the same distinct physical device pair in every mode. In shared mode rank0 selects logical0 and rank1 selects logical1; the actual OPALX Kokkos configuration independently prints these selections. The IPC-on preflight successfully exports/imports HIP IPC memory handles, verifies a peer device copy, and verifies MPI_Sendrecv of GPU buffers. Transfer timing uses64 bidirectional2MiB exchanges after4 warmups; reported GB/s is per direction using maximum elapsed time across ranks, not summed bidirectional bandwidth. This verifies capability/configuration, not the transport trace for each production MPI message.

The shared approach follows [LUMI's binding guidance](https://lumi-supercomputer.github.io/LUMI-training-materials/2day-20260422/202-Binding/). The original mapping was not shown to be incorrect: current LUMI guidance also supports custom GPU binding with allow-task-sharing. The explicit shared-visibility control separates binding changes from IPC changes.

## Native component costs

Seconds for the same4096 steps; percentages compare shared IPC on against shared IPC off:

{table(selected)}

Field halo time falls by about6.4%, while charge halo time rises by about16.8%; the inclusive solver and total runtime remain essentially unchanged. These are single captures, so those individual changes are observations rather than statistically established causal effects. Native timer regions overlap and rank maxima need not occur on the same rank; do not add the inclusive solver to its children or infer an exact global critical-path partition.

The faster standalone MPI exchange does not prove OPALX is using the same fast transport for every message. Packing/unpacking, allocation/resize, transverse guard clearing, synchronization and registration/cache behaviour are not separated by these timers. The frozen IPPL MPI archive already uses raw hipMalloc buffers rounded to64KiB; it should not be confused with generic Kokkos hipMallocAsync allocations. No allocator change was made. Source evidence is preserved in `source-audit/` with checksums.

Next measurements should split halo packing, MPI wait/transfer, unpacking and allocation/resize, and time the existing pusher barriers. Fixed full-ring slab imbalance remains a separate limitation from the preceding scaling investigation. This experiment does not support GPU-IPC configuration alone as the dominant end-to-end fix.

## Beam diagnostics

Every variant retains all131072 exact particle IDs, finite six-dimensional final states, the identical final time8.192e-8s, and5 finite49-column SDDS records with matching sample times and no particle loss. Maximum relative final spread change is **{spread:.3e}**; maximum matched-particle RMS difference divided by baseline spread is **{rms:.3e}**. Comparisons use the same two-rank IDs and identical input-row assignment. All existing applicable longitudinal/phase range checks pass without changing tolerances.

{table(long[['variant','particles','sigma_s_m','sigma_E_MeV','first_gap_particles','first_gap_phase_mean_rad','first_gap_phase_sigma_rad']])}

![Longitudinal comparison](ipc-longitudinal-comparison.png)

The longitudinal histogram uses every particle's first station1 crossing at45degrees, with s=−βc(t−Tref/8) and kinetic-energy offset relative to300MeV. All131072 particles reach that station within the short interval. First-gap phase is checked on131016 identical crossing IDs;56 leading particles start beyond the25degree gap and do not cross it again during this interval. This is not particle loss. The second RF gap is not reached. Full-turn matching, both-gap voltage reconstruction, NAFF tunes and production runtime per turn remain unmeasured by this short test.

## Files and reproduction

LUMI campaign: `{json.loads((R/'jobs.json').read_text())['root']}`. Job24169254 COMPLETED0:0,5:02 allocation; application/preflight coordinator workload{s['workload_wall_s']:.2f}s. Raw H5/stat/rank logs remain with each variant. Verified compact evidence archive SHA256 `{json.loads((R/'collection-receipt.json').read_text())['sha256']}`; all analysis/workflow SHA entries were checked. Small source-audit files have a separate SHA manifest.

`run.sbatch`, `run_experiment.py`, `select_rank.py` and `device_probe.cpp` preserve the exact experiment and binding. The only compiled addition is the tiny HIP/MPI validation program (`CC -O2 -std=c++17 device_probe.cpp -o bin/device_probe`); OPALX was not rebuilt. `stage_submit.py` stages/submits once, rejecting partial or duplicate campaigns. Reproduction needs a new campaign/output name to preserve current results.

Local reduction/figures:

```sh
/Users/adelmann/.venv-h6/bin/python {R}/write_report.py
```

Remote reduction: load cray-python/3.11.7, set PYTHONPATH to `/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps`, then run `python analyse_remote.py` in the campaign root. No solver source, MPI barriers, production launch settings or existing results were modified by this experiment.
'''
(R/'README.md').write_text(text);print(table(controls));print('IPC change%',main_delta,'vsoriginal%',total_delta,'spread',spread,'RMS',rms)
