from pathlib import Path
import csv,json,collections
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130/emittance-50/outputs/trace-candidate-24170448/hardware')
k=list(csv.DictReader(next(r.rglob('*kernel_trace.csv')).open()));cs=sorted((x for x in k if x['Kernel_Name']=='Boris::spatialCandidates'),key=lambda x:int(x['Start_Timestamp']));begin=int(cs[100]['Start_Timestamp']);end=int(cs[-1]['End_Timestamp']);groups={}
for i,x in enumerate(k):
 if x['Kernel_Name']not in ['Kokkos::ViewFill-1D','Kokkos::Initialization Complete'] or not(begin<=int(x['Start_Timestamp'])<end):continue
 g=groups.setdefault(x['Kernel_Id'],dict(name=x['Kernel_Name'],calls=0,gpu_ns=0,prev=collections.Counter(),next=collections.Counter()))
 g['calls']+=1;g['gpu_ns']+=min(int(x['End_Timestamp']),end)-max(int(x['Start_Timestamp']),begin);g['prev'][k[i-1]['Kernel_Name']]+=1;g['next'][k[i+1]['Kernel_Name']]+=1
for g in groups.values():g['prev']=dict(g['prev']);g['next']=dict(g['next'])
print('CONTEXTS='+json.dumps(groups),flush=True)
