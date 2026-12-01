from pathlib import Path
import csv,bisect,collections,json
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130/emittance-50/outputs/trace-candidate-24170448/hardware')
k=list(csv.DictReader(next(r.rglob('*kernel_trace.csv')).open()));cs=sorted((x for x in k if x['Kernel_Name']=='Boris::spatialCandidates'),key=lambda x:int(x['Start_Timestamp']));begin=int(cs[100]['Start_Timestamp']);end=int(cs[-1]['End_Timestamp'])
u=[x for x in k if x['Kernel_Name']=='Kokkos::ViewFill-1D' and begin<=int(x['Start_Timestamp'])<end];by=collections.Counter(x['Kernel_Id']for x in u);print('UNKNOWN_IDS='+json.dumps(by))
ids={x['Correlation_Id']for x in u};apis={x['Correlation_Id']:x for x in csv.DictReader(next(r.rglob('*hip_api_trace.csv')).open()) if x['Correlation_Id']in ids}
markers=[x for x in csv.DictReader(next(r.rglob('*marker_api_trace.csv')).open()) if begin-10000000<=int(x['Start_Timestamp'])<=end];markers.sort(key=lambda x:int(x['Start_Timestamp']));starts=[int(x['Start_Timestamp'])for x in markers]
counts=collections.Counter();seen=set()
for x in u:
 dims=tuple(x[n]for n in ['Grid_Size_X','Grid_Size_Y','Grid_Size_Z','Workgroup_Size_X']);counts[dims]+=1
 if dims in seen:continue
 seen.add(dims);a=apis.get(x['Correlation_Id']);t=int(a['Start_Timestamp'])if a else int(x['Start_Timestamp']);i=bisect.bisect_right(starts,t)
 print(json.dumps(dict(grid=dims,api=a['Function']if a else None,recent=[m['Function']for m in markers[max(0,i-12):i]])),flush=True)
print('FILL_GRIDS='+json.dumps({str(d):n for d,n in counts.items()}),flush=True)
