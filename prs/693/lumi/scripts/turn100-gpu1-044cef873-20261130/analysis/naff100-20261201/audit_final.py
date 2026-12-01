"""Read completed fit tables; audit rejection accounting and extrema on common IDs."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
W=Path(__file__).resolve().parent;O=W/'results';A=W/'audits';A.mkdir(exist_ok=True);B=W.parent.parent/'reference-10turn'
Q0={'x':3.2331550674403444,'y':2.813216350386136}
rows=[];winners=[];inputs={};bycount=[]
for e in [50,70,90]:
 F=O/('emittance-%s'%e)
 if not(F/'full100-diagnostics.json').exists():continue
 full=pd.read_csv(F/'particle-tunes-full100.csv.gz').set_index('source_row',drop=False).sort_index()
 prefix=pd.read_csv(F/'particle-tunes-first10.csv.gz').set_index('source_row',drop=False).sort_index()
 previous=pd.read_csv(B/('analysis/results/naff-comparison/emittance-%s/particle-tunes.csv.gz'%e)).set_index('source_row',drop=False).sort_index()
 for name,path in [('full',F/'particle-tunes-full100.csv.gz'),('first10',F/'particle-tunes-first10.csv.gz'),('previous10',B/('analysis/results/naff-comparison/emittance-%s/particle-tunes.csv.gz'%e))]:inputs[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
 assert np.array_equal(full.index,np.arange(131072))and np.array_equal(prefix.index,full.index)and np.array_equal(previous.index,full.index)
 assert np.array_equal(full.s_initial_m,prefix.s_initial_m)
 core=abs(full.s_initial_m)<.15
 for axis in ['x','y']:
  q='Q'+axis;valid='valid_'+axis
  for name,data in [('full100',full),('first10',prefix),('previous10',previous)]:
   finite=np.isfinite(data[q]);edge=(data[q]>16/data.n_crossings)&(data[q]<4-16/data.n_crossings);coh=data['coherence_'+axis]>.35;phase=abs(data[q]-data['phase_'+q])<.05
   accepted=finite&edge&coh&phase;assert np.array_equal(accepted,data[valid])
   counts=dict(nonfinite=int((~finite).sum()),edge=int((finite&~edge).sum()),coherence=int((finite&edge&~coh).sum()),phase=int((finite&edge&coh&~phase).sum()),accepted=int(accepted.sum()));assert sum(counts.values())==len(data)
   ccounts=dict(nonfinite=int((~finite&core).sum()),edge=int((finite&~edge&core).sum()),coherence=int((finite&edge&~coh&core).sum()),phase=int((finite&edge&coh&~phase&core).sum()),accepted=int((accepted&core).sum()));assert sum(ccounts.values())==int(core.sum())
   row=dict(emittance=e,axis=axis,window=name,particles=len(data),core_particles=int(core.sum()),**counts,**{'core_'+k:v for k,v in ccounts.items()})
   for count in sorted(data.n_crossings.unique()):
    selected=data.n_crossings==count
    bycount.append(dict(emittance=e,axis=axis,window=name,records=int(count),particles=int(selected.sum()),nonfinite=int((selected&~finite).sum()),edge=int((selected&finite&~edge).sum()),coherence=int((selected&finite&edge&~coh).sum()),phase=int((selected&finite&edge&coh&~phase).sum()),accepted=int((selected&accepted).sum()),core_particles=int((selected&core).sum()),core_nonfinite=int((selected&core&~finite).sum()),core_accepted=int((selected&core&accepted).sum())))
   good=core&accepted;win=data.loc[good,q].idxmin();row.update(delta_Q=float(data.loc[win,q]-Q0[axis]),winning_source_row=int(win));rows.append(row)
  common=core&full[valid]&prefix[valid];previous_common=core&full[valid]&previous[valid]
  for name,data in [('full100',full),('first10',prefix),('previous10',previous)]:
   win=int(data.loc[core&data[valid],q].idxmin());v=dict(emittance=e,axis=axis,window=name,source_row=win)
   for compare,frame in [('full100',full),('first10',prefix),('previous10',previous)]:v[compare+'_Q']=float(frame.loc[win,q]);v[compare+'_valid']=bool(frame.loc[win,valid]);v[compare+'_finite']=bool(np.isfinite(frame.loc[win,q]))
   v.update(common_full_prefix_core=int(common.sum()),common_full_prefix_full_delta=float(full.loc[common,q].min()-Q0[axis]),common_full_prefix_prefix_delta=float(prefix.loc[common,q].min()-Q0[axis]),common_full_previous_core=int(previous_common.sum()),common_full_previous_full_delta=float(full.loc[previous_common,q].min()-Q0[axis]),common_full_previous_previous_delta=float(previous.loc[previous_common,q].min()-Q0[axis]));winners.append(v)
pd.DataFrame(rows).to_csv(A/'acceptance-audit.csv',index=False);pd.DataFrame(winners).to_csv(A/'extreme-disposition.csv',index=False)
pd.DataFrame(bycount).to_csv(A/'acceptance-by-record-count.csv',index=False)
(A/'acceptance-audit-provenance.json').write_text(json.dumps(dict(producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),inputs=inputs,note='Unchanged validity formula; exclusive rejection categories ordered nonfinite, edge, coherence, phase'),indent=2)+'\n')
print(pd.DataFrame(rows).to_string(index=False),flush=True)
