"""Summarize read-only geometry measurements; no production boundary fix is applied."""
from pathlib import Path
import hashlib,json,subprocess
import numpy as np,pandas as pd
root=Path(__file__).resolve().parent
j=json.loads((root/'geometry.json').read_text())
scan=pd.read_csv(root/'seam-scan.csv');snap=pd.read_csv(root/'epsilon-scan.csv')
s0=next(s for s in j['sectors'] if s['name']=='SM0')
s7=next(s for s in j['sectors'] if s['name']=='SM7')
assert s0['inside']==s7['inside']==1
assert s0['theta_rad']==0 and s7['theta_minus_exit_ulps']==-1
assert (scan['support_count']==scan['body_count']).all()
assert (scan['support_count']!=1).any()
assert (snap['snapped_owners']==0).any() and (snap['snapped_owners']==2).any()
centres=np.array([s['centre_m'] for s in j['sectors']])
records=[]
for s in j['sectors']:
 records.append({key:s[key] for key in ['name','nominal_radius_m','theta_rad','theta_minus_exit_rad','theta_minus_exit_ulps','inside']})
pd.DataFrame(records).to_csv(root/'angles.csv',index=False)
summary=dict(probe_position_m=j['probe_position_m'],scan_queries=len(scan),
             original_support_counts=scan['support_count'].value_counts().sort_index().to_dict(),
             naive_local_snap_queries=len(snap),
             naive_local_snap_counts=snap['snapped_owners'].value_counts().sort_index().to_dict(),
             maximum_sector_centre_displacement_m=float(np.max(np.linalg.norm(centres,axis=1))),
             sm0_theta_rad=s0['theta_rad'],sm7_theta_rad=s7['theta_rad'],exit_angle_rad=s7['angle_rad'],
             sm7_exit_error_ulps=s7['theta_minus_exit_ulps'],
             sm0_vertical_field_T=s0['local_field_T'][1],sm7_vertical_field_T=s7['local_field_T'][1],
             double_counted_vertical_field_T=s0['local_field_T'][1]+s7['local_field_T'][1],
             production_files_changed=False,guard_unchanged=True,fix_status='proposal only',overlaps='deferred')
assert not subprocess.check_output(['git','status','--porcelain'],cwd='/Users/adelmann/git/opalx-match').strip()
(root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir() if p.suffix in {'.cpp','.py','.csv','.json'}}
(root/'sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
print(json.dumps(summary,indent=2))
