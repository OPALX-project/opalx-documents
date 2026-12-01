from pathlib import Path
import csv,bisect,collections,json
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130/emittance-50/outputs/trace-candidate-24170448/hardware')
k=list(csv.DictReader(next(r.rglob('*kernel_trace.csv')).open()));cs=sorted((x for x in k if x['Kernel_Name']=='Boris::spatialCandidates'),key=lambda x:int(x['Start_Timestamp']));begin=int(cs[100]['Start_Timestamp']);end=int(cs[-1]['End_Timestamp'])
u=[x for x in k if x['Kernel_Name']=='Kokkos::Initialization Complete' and begin<=int(x['Start_Timestamp'])<end];by=collections.Counter(x['Kernel_Id']for x in u);print('UNKNOWN_IDS='+json.dumps(by))
ids={x['Correlation_Id']for x in u};apis={x['Correlation_Id']:x for x in csv.DictReader(next(r.rglob('*hip_api_trace.csv')).open()) if x['Correlation_Id']in ids}
markers=[x for x in csv.DictReader(next(r.rglob('*marker_api_trace.csv')).open()) if begin-10000000<=int(x['Start_Timestamp'])<=end];markers.sort(key=lambda x:int(x['Start_Timestamp']));starts=[int(x['Start_Timestamp'])for x in markers]
seen=set()
for x in u:
 if x['Kernel_Id']in seen:continue
 seen.add(x['Kernel_Id']);a=apis.get(x['Correlation_Id']);t=int(a['Start_Timestamp'])if a else int(x['Start_Timestamp']);i=bisect.bisect_right(starts,t)
 parents=[m['Function']for m in markers if int(m['Start_Timestamp'])<=t<int(m['End_Timestamp'])]
 print(json.dumps(dict(kernel_id=x['Kernel_Id'],calls=by[x['Kernel_Id']],api=a['Function']if a else None,parents=parents[-8:],recent=[m['Function']for m in markers[max(0,i-5):i]])))
 if len(seen)>=20:break
