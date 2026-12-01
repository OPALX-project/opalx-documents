from pathlib import Path
import numpy as np,pandas as pd,json,warnings,hashlib
from concurrent.futures import ProcessPoolExecutor
import analyze_naff_full10 as naff
W=Path(__file__).resolve().parent;O=W/'results';rows=[]
first=pd.read_csv(O/'emittance-50/particle-tunes-first10.csv.gz').set_index('id')
with ProcessPoolExecutor(max_workers=2)as pool:
 for p in sorted(O.glob('calibration-signals-50-0-*.npz')):
  with np.load(p)as z:signals=z['signal'];ids=z['id'];axis=str(z['axis']);old=z['frequency']
  serial,se=naff.estimate_batch(signals);worker,we=pool.submit(naff.estimate_batch,signals).result()
  for i,n in enumerate(ids):
   same=bool(serial[i]==worker[i] or(np.isnan(serial[i])and np.isnan(worker[i])));assert same
   row=dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),id=int(n),source_row=int(n),axis=axis,samples=signals.shape[1],saved_frequency=float(old[i]),serial_frequency=float(serial[i]),worker_frequency=float(worker[i]),both_nan=bool(np.isnan(serial[i])and np.isnan(worker[i])),finite=bool(np.isfinite(serial[i])),core=bool(abs(first.loc[n,'s_initial_m'])<.15),s_initial_m=float(first.loc[n,'s_initial_m']),prefix_Q=float(first.loc[n,'Q'+axis]),prefix_valid=bool(first.loc[n,'valid_'+axis]),serial_events=se,worker_events=we)
   rows.append(row)
assert rows and all(x['both_nan']for x in rows),rows
(O/'saved-signal-replay.json').write_text(json.dumps(dict(status='PASS',rows=rows,exact_same_nan=len(rows)),indent=2)+'\n');print(json.dumps(dict(status='PASS',count=len(rows),ids=[x['id']for x in rows],axes=[x['axis']for x in rows],core=sum(x['core']for x in rows),exceptions=sum(v['type']=='exception'for x in rows for v in x['serial_events']+x['worker_events']))),flush=True)
