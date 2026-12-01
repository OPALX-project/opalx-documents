#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os
cache=Path(__file__).resolve().parent/"plot-cache"
cache.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR",str(cache))
os.environ.setdefault("XDG_CACHE_HOME",str(cache))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent;A=R/'evidence/analysis'
for line in (R/'evidence/analysis-evidence.sha256').read_text().splitlines():
 h,n=line.split('  ',1);assert hashlib.sha256((R/'evidence'/n).read_bytes()).hexdigest()==h,n
s=json.loads((A/'summary.json').read_text());reg=pd.read_csv(A/'registers-and-scratch.csv').set_index('kokkos_label');mem=pd.read_csv(A/'occupancy-and-memory.csv').set_index('kokkos_label')
groups=pd.read_csv(A/'steady-kernel-groups.csv');tele=pd.read_csv(A/'gpu-telemetry.csv');tele['time_s']=(tele.timestamp_ns-tele.timestamp_ns.iloc[0])/1e9
agent=pd.read_csv(A/'agent-info.csv');gpu=agent.loc[agent.Agent_Type.eq('GPU')].iloc[0]
labels={'Enge::functionHost()':'Enge derivatives','ScalingFFAMagnet::getCylindricalCoordinates()':'FFA coordinates','ScalingFFAMagnet::getFieldValue()':'FFA field','Boris::spatialCandidates':'Candidate scan','rotateBunchTo':'Frame rotation','transformBunchTo':'Frame translation','ScalingFFAMagnet::phiSpiral':'Spiral-angle copy'}
selected=list(labels)[:5];name=[labels[n]for n in selected]
peak=s['observed_peak_used_bytes'];capacity=s['GPU_capacity_bytes'];plateau=tele.loc[tele.phase.eq('tracking')&tele.used_bytes.eq(peak)]
assert len(plateau)>=3
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':11,'pdf.fonttype':42,'savefig.dpi':220})
fig,axes=plt.subplots(2,2,figsize=(13.2,9.2),layout='constrained')
ax=axes[0,0];g=groups.iloc[::-1];ax.barh(g.category,g.gpu_share_percent,color='#347b8c');ax.set(xlabel='Share of traced kernel execution time [%]',title='GPU execution costs after warmup');ax.set_xlim(0,max(g.gpu_share_percent)*1.2)
for i,v in enumerate(g.gpu_share_percent):ax.text(v+.35,i,f'{v:.1f}%',va='center',fontsize=9)
ax=axes[0,1];vals=mem.loc[selected].OccupancyPercent;ax.barh(name,vals,color='#456fa1');ax.invert_yaxis();ax.set(xlabel='Achieved occupancy [% of hardware maximum]',title='Targeted counter replay: median of six dispatches',xlim=(0,100))
for i,(key,v)in enumerate(vals.items()):ax.text(v+1,i,f'{v:.1f}% · {int(reg.loc[key,"VGPR"])} VGPR · {int(reg.loc[key,"private_scratch_bytes"])} B private',va='center',fontsize=8.2)
ax=axes[1,0];ax.plot(tele.time_s,tele.gpu_use_percent,color='#2457a6',lw=1.6,label='GPU busy [%]');ax.fill_between(tele.time_s,0,tele.gpu_use_percent,color='#2457a6',alpha=.1);ax.set(xlabel='Time from first telemetry sample [s]',ylabel='GPU busy [%]',ylim=(-2,105),title='Clean replay: GPU activity and VRAM')
ax2=ax.twinx();ax2.plot(tele.time_s,tele.used_bytes/2**30,color='#ba6b16',lw=1.6,label='VRAM used [GiB]');ax2.set(ylabel='VRAM used [GiB]',ylim=(0,max(2.,peak/2**30*1.25)))
h,l=ax.get_legend_handles_labels();h2,l2=ax2.get_legend_handles_labels();ax.legend(h+h2,l+l2,loc='upper left',frameon=True,fontsize=9)
ax.text(.02,.65,f'Observed peak: {peak/2**30:.2f} GiB / {capacity/2**30:.0f} GiB\nSMI sampling: approximately 1 Hz',transform=ax.transAxes,fontsize=9)
ax=axes[1,1];reads=mem.loc[selected].FetchSize/1024;writes=mem.loc[selected].WriteSize/1024
ax.barh(name,reads,color='#347b8c',label='Read');ax.barh(name,writes,left=reads,color='#d8a54c',label='Write');ax.invert_yaxis();ax.set(xlabel='SDK video-memory traffic [MiB / dispatch]',title='Enge has the largest measured memory traffic');ax.legend(loc='lower right',frameon=False)
fig.suptitle('PRAB 2D5: GPU utilization, occupancy and private memory',fontsize=16)
fig.get_layout_engine().set(rect=(0,.055,1,.95))
fig.text(.02,.018,'50 π mm mrad · 131,072 particles · gfx90a · 512-step trace, 128-step counter replay · extra OPALX timers off\nGPU trace changes scheduling: the 57.1% traced kernel-busy fraction is distinct from clean-run SMI busy and per-kernel occupancy.',fontsize=9)
for ext in ['png','pdf']:fig.savefig(R/('gpu-hardware-overview.'+ext))
plt.close(fig)
work=sum(s[k]for k in ['first_profile_workload_s','extra_memory_workload_s','extra_occupancy_workload_s'])
maxwidth=max(v['max_spread_relative_change']for v in s['beam_validation']);maxrms=max(v['max_RMS_delta_over_spread']for v in s['beam_validation'])
lines=['# PRAB GPU hardware profile','',
'ROCm tracing, hardware counters and owned-GPU memory sampling are working on the existing Release (-O3 -DNDEBUG), gfx90a executable. No OPALX implementation or numerical tolerance changed. The 50 pi mm mrad case retains 131072 macroparticles in every replay.', '',
f'Total application/profile workload across the initial capture and two focused follow-ups: **{work:.1f} s** (about 2 min 51 s). Jobs: trace/counters **24158121**, memory sampling **24158222**, occupancy/byte metrics **24158269**; all completed 0:0.', '',
'![GPU hardware overview](gpu-hardware-overview.png)','',
'## Main findings','',
f'- Clean replay, at the stable peak-memory plateau: sampled GPU busy **{plateau.gpu_use_percent.min():.0f}–{plateau.gpu_use_percent.max():.0f}%** over {len(plateau)} approximately one-second samples. This measures GPU activity, not wave occupancy.',
f'- Observed VRAM peak **{peak/2**30:.3f} GiB** out of **{capacity/2**30:.3f} GiB** ({100*peak/capacity:.2f}%). Global memory capacity has substantial headroom.',
'- Enge: **64 VGPR/thread, 768 bytes private scratch/thread, 13.6% achieved occupancy**. Private scratch can hold addressable arrays and/or spilled registers; these measurements do not distinguish the two.',
'- FFA coordinates/field: **96/92 VGPR/thread**, no private scratch, **24.4/31.7%** occupancy. Candidate selection uses **116 VGPR/thread**, with **32.9%** occupancy. Register count alone therefore does not explain all occupancy differences.',
'- All sampled kernels launch **1024 threads per workgroup**. That large launch shape is worth testing alongside workspace changes; this profile does not establish a better block size.',
'- Enge reads approximately **25.60 MiB** and writes **57.57 MiB** per sampled dispatch. These are SDK FetchSize/WriteSize metrics, which include cache/memory effects, rather than software payload sizes.', '',
'## Kernel resource measurements','',
'| Kernel | VGPR/thread | SGPR/wave | Private scratch B/thread | Occupancy % | Read MiB/dispatch | Write MiB/dispatch |',
'|---|---:|---:|---:|---:|---:|---:|']
for key,title in labels.items():
 a=reg.loc[key];b=mem.loc[key];lines.append('| %s | %d | %d | %d | %.2f | %.3f | %.3f |'%(title,a.VGPR,a.SGPR,a.private_scratch_bytes,b.OccupancyPercent,b.FetchSize/1024,b.WriteSize/1024))
lines += ['',
'Occupancy is the installed ROCm SDK OccupancyPercent derived metric. Values are medians of six selected dispatches per kernel. They are not percentages of wall time and should not be interpreted as the GPU being idle for the remaining percentage.', '',
'## Timing interpretation','',
f'The instrumented trace contains a {s["steady_window_s"]:.3f} s window after 100 warmup steps, with {s["steady_dispatches"]} kernel dispatches. Unioned kernel execution occupies {s["steady_kernel_busy_s"]:.3f} s ({s["steady_kernel_busy_percent"]:.2f}%). This trace enabled HIP API, Kokkos/ROCtx markers, kernel/copy and scratch tracing. Its 28.32 s application wall time versus 18.95 s clean wall time demonstrates material instrumentation overhead. The 57.1% fraction describes that traced execution, not production utilization. Clean SMI measurements show 95–99% busy during the stable allocation plateau.', '',
'The GPU-time categories are a disjoint classification of kernel names; they are not the native end-to-end wall-time distribution. Native startup, host traversal, synchronization and diagnostic I/O must be considered separately. SDK memory request counts can include cache and interface effects; these samples do not prove DRAM bandwidth saturation.', '',
'## What to optimize next','',
'1. Reduce the general Enge workspace lifetime/footprint. Reuse one edge workspace and retain only the first edge derivative prefix; consider order-sized implementations for every supported derivative order, retaining arbitrary coefficients and the generic path. Measure both scratch traffic and resulting register usage.',
'2. Test general GPU workgroup choices, such as 128/256 against 1024, for fringe and field kernels. Smaller blocks are an experiment, not a guaranteed occupancy or runtime improvement.',
'3. Then evaluate coordinate/fringe/field fusion and frame-aware contribution accumulation. The current resource measurements argue for checking register/private-memory growth before a large fused kernel. A change from View to mdspan by itself does not alter execution or guarantee register allocation.', '',
'No field-map-specific coefficients, cutoffs, interpolation tables or reduced expansion orders are proposed. Implementations still require arbitrary-coefficient/order tests on 1/2/4 MPI ranks, paired profiling-off timing, and beam/RF/tune regression checks.', '',
'## Validation and limitations','',
f'All matched 512-step replays finish at the identical physical time and retain all 131072 IDs with finite coordinates/momenta. Maximum relative final spread difference: **{maxwidth:.3e}**; maximum matched-particle RMS difference normalized by beam spread: **{maxrms:.3e}**. The 128-step occupancy replay separately passes retention, finite-state and time checks. These short runs do not provide a complete revolution or new tune/RF validation; the preceding full-ten-turn campaign supplies that validation.', '',
'The first telemetry helper used time.time_ns, unavailable in the native Python 3.6 environment. Only that sampler was corrected and replayed; all first-job tracing/counter captures succeeded. v1/v2 helpers and logs are preserved. Counter-only SDK output retains compiled C++ names, so analysis maps the verified evaluator lambda order and source function names to their Kokkos labels; original names are retained in counter-samples.csv.', '',
f'The GPU agent reports {int(gpu.Cu_Count)} CUs, {int(gpu.Max_Waves_Per_Cu)} maximum waves/CU, and product {gpu.Product_Name}. Memory sampling selects only HIP device 0 by its verified PCI bus ID, then the matching SMI card. The small sampler context is included in reported VRAM; one-second sampling can miss shorter peaks.', '',
'## Reproduction and data','',
'Campaign:', '',
'```text','/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130','```','',
'Raw trace/counter CSVs remain under emittance-50/outputs/*/hardware/. Compact analysis CSVs, GPU telemetry, metric definitions and hash references are in analysis/. The initial script, corrected sampler and occupancy replay remain at campaign root. Native profiling timers were disabled for all captures. Sources/binary/input digests are recorded in request.json and evidence manifests.', '',
'Verified compact evidence archive SHA256: `'+json.loads((R/'collection-receipt.json').read_text())['sha256']+'`.', '',
'Reproduce the reduction on LUMI with its existing CrayPython 3.11.7 and naff-python311-deps environment:', '',
'```sh','python analyse_remote.py','```','',
'Regenerate this local report/figures:', '',
'```sh','/Users/adelmann/.venv-h6/bin/python /Users/adelmann/git/opalx/output/prab-gpu-hardware-profile-20261130/make_report.py','```','',
'Counter field semantics and metric definitions: [ROCm SDK 0.5 tracing/counters](https://rocm.docs.amd.com/projects/rocprofiler-sdk/en/docs-6.3.3/how-to/using-rocprofv3.html); installed definitions are preserved in evidence/analysis/metric-definitions.txt.']
(R/'README.md').write_text('\n'.join(lines)+'\n')
print('Wrote overview PNG/PDF and report; workload',work,'s; plateau samples',len(plateau))
