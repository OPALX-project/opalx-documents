"""Analyze native runs; distinguish finite samples, projection and complete crossings."""
from pathlib import Path
import json,re,hashlib
import numpy as np
import pandas as pd
import h5py
from tune_tools import match_fractions
HERE=Path(__file__).resolve().parent
records=json.loads((HERE/'run-results.json').read_text())
defaults=[json.loads(f.read_text()) for f in (HERE/'default-dba').glob('*/result.json') if '-turns1/' in str(f)]
if len(defaults)==4:records=[j for j in records if j['case']!='dba']+defaults
def cov(x):return np.cov(x,rowvar=False,ddof=0)
def error(a,b):return float(np.linalg.norm((a-b)/np.sqrt(np.outer(np.diag(b),np.diag(b))))/2)
def actions(c):return [float(np.sqrt(max(0.,np.linalg.det(c[k:k+2,k:k+2])))) for k in (0,2)]
def projector(source,rotation):
 a=np.asarray(source['laboratory_to_section_rotation']);u=a@np.asarray(source['launch_momentum_p_mc'])
 bx,by,bz=source['section_magnetic_field_T'];kappa=source['charge_e']*299792458/source['mass_eV']
 gx=kappa*(u[1]*bz-u[2]*by)/u[2];gy=kappa*(u[2]*bx-u[0]*bz)/u[2]
 q=a@rotation.T;g=np.zeros((4,6))
 for i in range(3):
  g[0,2*i]=q[0,i]-u[0]/u[2]*q[2,i];g[1,2*i]=-gx*q[2,i];g[1,2*i+1]=q[0,i]
  g[2,2*i]=q[1,i]-u[1]/u[2]*q[2,i];g[3,2*i]=-gy*q[2,i];g[3,2*i+1]=q[1,i]
 return g
rows=[]
for job in records:
 d=Path(job['directory']);mode=job['mode'];log=Path(job['log']).read_text(errors='replace')
 row={k:job[k] for k in ('tag','case','mode','ranks','current_A','exit_code','wall_s','cof','match','completed_turn')}
 row['status']='complete' if job['exit_code']==0 and job['completed_turn'] else 'failed'
 if not job['match']:
  if 'overlaps are deferred' in log:row['status']='overlap guard'
  elif 'MATCH requires two stable' in log:row['status']='unstable modes' if 'outer iteration' not in log else 'frozen-map rejection'
  else:row['status']='MATCH rejection'
 cofd=d/f'{mode}-cof.json'
 if cofd.exists():
  co=json.loads(cofd.read_text())['orbits'][0];row['energy_MeV']=co['reference']['kinetic_energy_MeV'];row['cof_residual']=co['solution']['closure_residual']
  row['cof_spectrum']=co['optics'].get('eigenvalues');row['cof_duration_s']=co['diagnostics']['return_duration_s']
  full=co['optics'].get('full_tunes',{});row['cof_full_tune_status']=full.get('status','unavailable')
  row['cof_Qx']=full.get('horizontal_radial');row['cof_Qy']=full.get('vertical')
  row['cof_tune_method']=full.get('method');row['cof_tune_diagnostic']=full.get('diagnostic')
  fractions=co['optics'].get('fractional_modes',[])
  for i,fraction in enumerate(fractions,1):row[f'cof_positive_eigenphase_{i}']=fraction.get('tune')
  row['cof_json_sha256']=hashlib.sha256(cofd.read_bytes()).hexdigest()
 if job['match']:
  m=json.loads((d/f'{mode}-match.json').read_text());target=np.asarray(m['covariance']);row['target_covariance']=target.tolist()
  row['match_json_sha256']=hashlib.sha256((d/f'{mode}-match.json').read_bytes()).hexdigest()
  row['phases']=m['mode_fractional_phases'];row['match_residual']=m['diagnostics']['periodic_residual'];row['target_actions']=actions(target)
  row['match_phase_1'],row['match_phase_2']=m['mode_fractional_phases']
  row['match_mode_order']=m['mode_order'];row['match_tune_convention']='positive_imaginary_eigenphases_in_cycles_not_full_tunes'
  row['match_nu_x'],row['match_nu_y']=match_fractions(m)
  row['match_fractional_tune_method']='uncoupled_block_eigenphase_with_sign_of_M12_no_integer_part'
  initial=re.search(r'Cov Matrix :\s*\n((?:[^\n]*\* (?:[-+\d.eE]+\s+){5}[-+\d.eE]+\s*\n){6})',log)
  if initial:
   c=np.array([[float(v) for v in line.split('* ')[-1].split()] for line in initial[1].strip().splitlines()])
   p=np.asarray(m['source']['launch_momentum_p_mc']);n=p/np.linalg.norm(p);ex=np.cross([0,1,0],n);ex/=np.linalg.norm(ex);ey=np.cross(n,ex);rot=np.array([ex,ey,n])
   g=projector(m['source'],rot);ci=g@c@g.T
   row['initial_covariance']=ci.tolist();row['initial_target_error']=error(ci,target);row['initial_actions']=actions(ci)
  h5=d/f'{mode}.h5'
  if h5.exists():
   with h5py.File(h5) as f:
    group=f[sorted(f,key=lambda k:int(k.split('#')[-1]))[-1]]
    q=np.array([group[name][:] for name in ('x','px','y','py','z','pz')]).T
    rp=np.asarray(group.attrs['RefPartP']);rr=np.asarray(group.attrs['RefPartR']);row['final_time_s']=float(group.attrs['TIME'][0])
    row['particles']=len(q);row['unique_ids']=len(np.unique(group['id']));row['finite']=bool(np.isfinite(q).all());row['total_charge_C']=float(np.sum(group['q']))
    row['reference_position_return_m']=float(np.linalg.norm(rr-np.asarray(m['source']['launch_position_m'])))
    row['reference_momentum_return_mc']=float(np.linalg.norm(rp-np.asarray(m['source']['launch_momentum_p_mc'])))
    row['global_steps']=int(group.attrs['GlobalTrackStep'][0]);row['common_time_covariance']=cov(q).tolist()
    # Reference stays in the median plane. Its moving frame preserves vertical y.
    assert abs(rp[1])/np.linalg.norm(rp)<1e-10
    n=rp/np.linalg.norm(rp);ex=np.cross([0,1,0],n);ex/=np.linalg.norm(ex);ey=np.cross(n,ex);rot=np.array([ex,ey,n])
    projected=q@projector(m['source'],rot).T;cf=cov(projected)
    row['tangent_projected_final_covariance']=cf.tolist();row['tangent_projected_target_error']=error(cf,target)
    row['tangent_projected_rms_ratio']=(np.sqrt(np.diag(cf)/np.diag(target))).tolist()
    row['tangent_projection_note']='Linear section projection of a common-time snapshot, not exact individual crossings.'
  work=re.search(r'Boris boundary trials=(\d+), rejected=(\d+)',log)
  if work:row['boundary_trials'],row['boundary_rejected']=map(int,work.groups())
 # Exact first-return sample comes from a supplemental two-reference-turn collection.
 vd=(HERE/'default-dba'/job['tag'].replace('-turns1','-turns2')/'dba' if '-turns1' in job['tag'] else HERE/'section-validation'/job['tag']/job['case']);ph5=vd/f'{mode}-section.h5'
 if ph5.exists() and job['match']:
  try:
   with h5py.File(ph5) as f:
    columns={name:np.concatenate([g[name][:] for g in f.values()]) for name in ('x','y','z','px','py','pz','time','id')}
   mask=(columns['time']>.5*row['cof_duration_s'])&(columns['time']<1.5*row['cof_duration_s'])
   ids=columns['id'][mask];row['first_return_particles']=len(ids);row['first_return_unique_ids']=len(np.unique(ids))
   row['complete_first_return']=len(ids)==job['particles'] and len(np.unique(ids))==job['particles']
   if row['complete_first_return']:
    a=np.asarray(m['source']['laboratory_to_section_rotation']);origin=np.asarray(m['source']['section_origin_m'])
    pos=(np.array([columns[k][mask] for k in ('x','y','z')]).T-origin)@a.T
    mom=np.array([columns[k][mask] for k in ('px','py','pz')]).T@a.T
    xy=np.column_stack([pos[:,0],mom[:,0],pos[:,1],mom[:,1]])
    cf=cov(xy);row['first_return_covariance']=cf.tolist();row['first_return_target_error']=error(cf,target)
    row['first_return_rms_ratio']=np.sqrt(np.diag(cf)/np.diag(target)).tolist();row['first_return_actions']=actions(cf)
    row['projected_emittance_drift_percent']=(100*(np.array(actions(cf))/np.array(row['initial_actions'])-1)).tolist()
    row['max_projected_emittance_drift_percent']=float(np.max(np.abs(row['projected_emittance_drift_percent'])))
  except (OSError,ValueError):pass # Running HDF5 file; rerun this script after completion.
 rows.append(row)
(HERE/'analysis.json').write_text(json.dumps(rows,indent=2)+'\n')
flat=[{k:v for k,v in r.items() if not isinstance(v,(dict,list))} for r in rows]
pd.DataFrame(flat).sort_values(['case','mode','ranks']).to_csv(HERE/'results.csv',index=False)
keys=['case','mode','current_A','ranks','status','cof_full_tune_status','cof_Qx','cof_Qy','cof_tune_method','cof_tune_diagnostic','match_nu_x','match_nu_y','match_fractional_tune_method','match_phase_1','match_phase_2','match_mode_order']
pd.DataFrame(flat).reindex(columns=keys).sort_values(['case','mode','ranks']).to_csv(HERE/'tunes.csv',index=False)
print(pd.DataFrame(flat)[['case','mode','ranks','status','wall_s','particles','first_return_target_error'] if any('first_return_target_error' in r for r in rows) else ['case','mode','ranks','status','wall_s','particles']].to_string(index=False))
