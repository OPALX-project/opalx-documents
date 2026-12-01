from pathlib import Path
import csv,bisect,collections,json
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130/emittance-50/outputs/trace-candidate-24170448/hardware')
k=list(csv.DictReader(next(r.rglob('*kernel_trace.csv')).open()));cs=sorted((x for x in k if x['Kernel_Name']=='Boris::spatialCandidates'),key=lambda x:int(x['Start_Timestamp']));begin=int(cs[100]['Start_Timestamp']);end=int(cs[-1]['End_Timestamp'])
u=[x for x in k if x['Kernel_Name']=='Kokkos::Initialization Complete' and begin<=int(x['Start_Timestamp'])<end];by=collections.Counter(x['Kernel_Id']for x in u);print('UNKNOWN_IDS='+json.dumps(by))
ids={x['Correlation_Id']for x in u};apis={x['Correlation_Id']:x for x in csv.DictReader(next(r.rglob('*hip_api_trace.csv')).open()) if x['Correlation_Id']in ids}
markers=[x for x in csv.DictReader(next(r.rglob('*marker_api_trace.csv')).open()) if begin-10000000<=int(x['Start_Timestamp'])<=end];markers.sort(key=lambda x:int(x['Start_Timestamp']));starts=[int(x['Start_Timestamp'])for x in markers]
groups={}
for x in u:
 api=apis.get(x['Correlation_Id'],{}).get('Function','UNMATCHED');g=groups.setdefault(api,dict(calls=0,gpu_ns=0,ids=set()))
 g['calls']+=1;g['gpu_ns']+=min(int(x['End_Timestamp']),end)-max(int(x['Start_Timestamp']),begin);g['ids'].add(x['Kernel_Id'])
for g in groups.values():g['ids']=sorted(g['ids']);g['gpu_share_percent']=100*g['gpu_ns']/3961531958
print('GROUPS='+json.dumps(groups),flush=True)
print('FFT_MARKERS='+json.dumps(sorted({m['Function']for m in markers if 'FFT2D5 timing'in m['Function']})),flush=True)
