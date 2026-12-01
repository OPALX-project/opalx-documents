"""Compare repeated native KV MATCH with the independent periodic-envelope oracle."""
from pathlib import Path
import json,re,hashlib
import numpy as np
import pandas as pd
from tune_tools import match_fractions
HERE=Path(__file__).resolve().parent;OUT=HERE/'tune-validation'
oracle=pd.read_csv(OUT/'reference-2p5mm.csv').set_index('current_A')
coarse=pd.read_csv(OUT/'reference-5mm.csv').set_index('current_A')
old=pd.read_csv(HERE.parent/'dba-kv-tune-depression/reference-2p5mm.csv').set_index('current_A')
refinement=float(np.max(np.abs(oracle[['Qx','Qy']].values-coarse[['Qx','Qy']].values)))
historical=float(np.max(np.abs(oracle[['Qx','Qy']].values-old[['Qx','Qy']].values)))
assert refinement<1e-9 and historical<1e-12
matrices=pd.read_csv(OUT/'reference-2p5mm-envelope-matrices.csv')
eigen_radii=[float(max(abs(np.linalg.eigvals(row.reshape(4,4))))) for row in matrices.drop(columns='current_A').values]
radius_error=float(max(abs(np.array(eigen_radii)-oracle['envelope_radius_cell'].values)))
assert radius_error<1e-8
jobs=json.loads((OUT/'run-results.json').read_text());assert len(jobs)==20
rows=[]
for j in sorted(jobs,key=lambda r:(r['ns'],r['ranks'],r['current_A'])):
 d=Path(j['directory']);i=j['current_A'];ref=oracle.loc[i]
 row=dict(j);row.update(reference_Qx=float(ref.Qx),reference_Qy=float(ref.Qy),reference_eta_x=float(ref.eta_x),reference_eta_y=float(ref.eta_y),envelope_spectral_radius=float(ref.envelope_radius_cell))
 co=json.loads((d/'nonzero-current-cof.json').read_text())['orbits'][0];full=co['optics']['full_tunes'];row.update(cof_Qx=full['horizontal_radial'],cof_Qy=full['vertical'])
 row['cof_json_sha256']=hashlib.sha256((d/'nonzero-current-cof.json').read_bytes()).hexdigest()
 path=d/'nonzero-current-match.json'
 if j['exit_code']==0:
  m=json.loads(path.read_text());nu=np.array(match_fractions(m))
  previous=next((r for r in reversed(rows) if r['ns']==j['ns'] and r['ranks']==j['ranks'] and r['status']=='converged'),None)
  anchor=np.array([previous['Qx'],previous['Qy']] if previous else [row['cof_Qx'],row['cof_Qy']])
  # Integer branch follows the bare COF, by continuity through successful currents.
  # These samples have changes < 1/2 turn; do not treat this as general winding.
  q=nu+np.rint(anchor-nu);assert max(abs(q-anchor))<.5
  bare=np.array([row['cof_Qx'],row['cof_Qy']]);eta=q/bare
  row.update(status='converged',nu_x=float(nu[0]),nu_y=float(nu[1]),Qx=float(q[0]),Qy=float(q[1]),eta_x=float(eta[0]),eta_y=float(eta[1]),error_Qx=float(q[0]-ref.Qx),error_Qy=float(q[1]-ref.Qy),periodic_residual=m['diagnostics']['periodic_residual'],iterations=m['coasting_kv']['outer_iterations'],match_json_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
 else:
  log=(d/'run.log').read_text(errors='replace');error=re.search(r'KV outer iteration failed after (\d+) iterations: ([^\n]+)',log)
  assert error and not path.exists()
  row.update(status='outer iteration rejected',iterations=int(error[1]),diagnostic=error[2].strip())
 rows.append(row)
for ns in (16,32):
 for current in (0,100,1000,5000,10000):
  pair=[r for r in rows if r['ns']==ns and r['current_A']==current]
  assert len(pair)==2
  for key in ('status','iterations','cof_json_sha256','match_json_sha256','Qx','Qy','diagnostic'):assert pair[0].get(key)==pair[1].get(key),(ns,current,key)
pd.DataFrame(rows).sort_values(['current_A','ns','ranks']).to_csv(OUT/'comparison.csv',index=False)
(OUT/'comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
summary={'native_runs':len(rows),'converged':sum(r['status']=='converged' for r in rows),'rejected':sum(r['status']!='converged' for r in rows),'reference_points':len(oracle),'reference_step_refinement_max_tune_change':refinement,'reference_history_max_tune_change':historical,'independent_envelope_eigenvalue_radius_max_difference':radius_error,'rank_results_identical':True,'source_reference_sha256':hashlib.sha256((HERE.parent/'dba-kv-tune-depression/kv_reference.cpp').read_bytes()).hexdigest()}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
print(pd.DataFrame(rows).query('ranks==1')[['current_A','ns','status','Qx','Qy','error_Qx','error_Qy','iterations']].to_string(index=False))
