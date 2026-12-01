#!/usr/bin/env python3
"""Prepare existing LUMI case files for RF+finite spread; never execute tracking."""
from pathlib import Path
import json,math,re,hashlib,shutil,tarfile,argparse
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.special import ndtr,ndtri
from scipy.stats import qmc
from reference import Model,PERIOD
from reproduce import MASS,K,SPIRAL
ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--before',type=Path,default=ROOT/'before');parser.add_argument('--output',type=Path,default=ROOT/'prepared');parser.add_argument('--calibration',type=Path,default=ROOT/'local-rf-calibration.json');parser.add_argument('--rf-template',type=Path,default=ROOT/'local-rf-template.json');args=parser.parse_args()
BEFORE=args.before;OUT=args.output;OUT.mkdir(exist_ok=True)
N=131072;ENERGY=300.;V_GAP=60000.;DT=2e-11
cal=json.loads(args.calibration.read_text());frequency=cal['RF_Hz'];rf_period=cal['T0_s']
# No OPALX execution: reconstruct the previously validated magnetic closed-orbit optics for sampling.
m=Model(ENERGY);orb=m.solve();sol=solve_ivp(m.rhs,(0,PERIOD),np.r_[orb['radius_m'],orb['pr_over_p'],np.eye(2).ravel(),np.eye(2).ravel(),0.],method='DOP853',rtol=2e-12,atol=2e-13,max_step=.0005,dense_output=True)
cell_length=sol.y[-1,-1];bg0=math.sqrt(.3*(.3+2*MASS))/MASS
u=qmc.Sobol(4,scramble=True,seed=20261117).random_base2(17);a,b,c,ls=u.T
shell=2*np.column_stack([np.sqrt(a)*np.cos(2*np.pi*b),np.sqrt(a)*np.sin(2*np.pi*b),np.sqrt(1-a)*np.cos(2*np.pi*c),np.sqrt(1-a)*np.sin(2*np.pi*c)])
s0=1.5*ndtri(ndtr(-4)+(ndtr(4)-ndtr(-4))*ls)
grid=np.linspace(0,PERIOD,8193);arc=sol.sol(grid)[-1];inverse=PchipInterpolator(arc,grid)
cell=np.floor(s0/cell_length);localphi=inverse(s0-cell*cell_length);theta=localphi+cell*PERIOD
# Independent antithetic energy sampling: exact mean0 and rms0.6MeV; same realization in all three cases.
z=qmc.Sobol(1,scramble=True,seed=20261127).random_base2(16)[:,0]
z=ndtri(ndtr(-4)+(ndtr(4)-ndtr(-4))*z);de=np.r_[z,-z];de=de[np.random.default_rng(20261128).permutation(N)];de-=de.mean();de*=.6/de.std()
# Break digital-net correlations with the pre-existing KV Sobol coordinates.
assert max(abs(np.corrcoef(de,shell[:,j])[0,1]) for j in range(4))<.01
assert abs(np.corrcoef(de*de,a)[0,1])<.02
assert abs(de.mean())<1e-14 and abs(de.std()-.6)<1e-14
bg=np.sqrt((.3+de*.001)*(.3+de*.001+2*MASS))/MASS
scale=(bg/bg0)**(1/(K+1));phase=(theta-math.tan(SPIRAL)*np.log(scale))%PERIOD
transfer0=[]
for offset in [2,6]:
 mat=sol.y[offset:offset+4,-1].reshape(2,2);mu=math.acos(np.trace(mat)/2);beta=mat[0,1]/math.sin(mu);alpha=(mat[0,0]-mat[1,1])/(2*math.sin(mu))
 transfer0.append(np.array([[beta,-alpha],[-alpha,(1+alpha*alpha)/beta]]))

def particles(e,spread):
 ph=phase if spread else localphi;local=sol.sol(ph);sc=scale if spread else np.ones(N);mom=bg if spread else np.full(N,bg0)
 dev=np.zeros((N,4));eps=e*1e-6
 for plane,offset in enumerate([2,6]):
  mat=local[offset:offset+4].T.reshape(N,2,2);cov=eps*(mat@transfer0[plane]@mat.transpose(0,2,1))
  # beta(E)=a beta0; alpha unchanged. This keeps geometric betatron emittance fixed.
  cov[:,0,0]*=sc;cov[:,1,1]/=sc
  dev[:,2*plane:2*plane+2]=np.einsum('nij,nj->ni',np.linalg.cholesky(cov),shell[:,2*plane:2*plane+2])
 rr=sc*local[0]+dev[:,0];ur=local[1]+dev[:,1];wy=dev[:,3];t=np.sqrt(1-ur*ur-wy*wy)
 arr=np.column_stack([rr*np.cos(theta)-12,mom*(ur*np.cos(theta)-t*np.sin(theta)),dev[:,2],mom*wy,rr*np.sin(theta),mom*(ur*np.sin(theta)+t*np.cos(theta))])
 assert np.isfinite(arr).all();return arr,dev

# Copy the exact locally tested RF definitions. Names/placements/phases remain identical.
native=json.loads(args.rf_template.read_text())['input_text']
rf=[]
for name in ['RFFREQUENCY','RFAMPLITUDE0','RFPHASE0','RF0','RFAMPLITUDE1','RFPHASE1','RF1']:
 statement=re.search(r'(?m)^'+name+r':.*?;',native,re.S)[0]
 rf.append(statement.replace(', ', ',\n    '))
for j in [0,1]:
 statement=re.search(r'(?m)^G'+str(j)+r'C:.*?;',native,re.S)[0]
 statement=statement.replace(f'G{j}C:',f'RFGAP{j}:').replace(f'OUTFN="g{j}c"',f'OUTFN="rf-gap-{j}"')
 rf.append(statement.replace(', ', ',\n    '))
rftext='// RF configuration copied from the locally validated two-gap test.\n'+'\n\n'.join(rf)+'\n'
lattice=(BEFORE/'lattice.in').read_text().replace('Ring/probe definitions remain in the calling inputs. MAX_Y_POWER=2.','Ring definitions remain in the calling inputs. MAX_Y_POWER=5.\n// The RF elements below are activated only by tracking rings, not magnetic COF rings.')
(OUT/'lattice.in').write_text(lattice.rstrip()+'\n\n'+rftext)
metadata=[]
for e in [50,70,90]:
 case=f'emittance-{e}';d=OUT/case;d.mkdir(exist_ok=True)
 old=np.loadtxt(BEFORE/f'{case}-particles.dat',skiprows=2);pred,_=particles(e,False)
 error=float(abs(old-pred).max());assert error<2e-11,(e,error)
 new,dev=particles(e,True)
 np.savetxt(OUT/f'{case}-particles.dat',new,header=f'{N}\nx px y py z pz',comments='',fmt='%.17g')
 pmag=np.linalg.norm(new[:,[1,3,5]],axis=1);kin=MASS*1000*np.expm1(.5*np.log1p(pmag*pmag))
 assert abs(kin.mean()-300)<1e-10 and abs(kin.std()-.6)<1e-10
 label_path=f'analysis/{case}-source-labels.npz';target=OUT/label_path;target.parent.mkdir(exist_ok=True)
 with np.load(BEFORE/label_path) as f:labels={k:f[k] for k in f.files}
 assert np.max(abs(labels['s_initial_m']-s0[labels['source_row']]))<1e-12
 assert np.max(abs(labels['Jx_over_eps']-2*a[labels['source_row']]))<1e-12
 labels.update(delta_E_initial_MeV=de[labels['source_row']],reference_theta_initial_rad=theta[labels['source_row']],emittance_m_rad=np.array(e*1e-6),energy_spread_rms_MeV=np.array(.6))
 np.savez_compressed(target,**labels)
 eps_x=math.sqrt(np.linalg.det(np.cov(dev[:,:2],rowvar=False,bias=True)));eps_y=math.sqrt(np.linalg.det(np.cov(dev[:,2:],rowvar=False,bias=True)))
 record=dict(emittance=e,count=N,old_generator_max_difference=error,mean_energy_MeV=float(kin.mean()),rms_energy_spread_MeV=float(kin.std()),mean_delta_E_MeV=float(de.mean()),relative_momentum_spread_rms=float(pmag.std()/bg0),sampled_sigma_s_m=float(s0.std()),sigma_s_E_correlation=float(np.corrcoef(s0,de)[0,1]),energy_squared_action_correlation=float(np.corrcoef(de*de,a)[0,1]),normalized_KV_shell_radius_squared_max_error=float(abs((shell*shell).sum(axis=1)-4).max()),intrinsic_KV_emittances_m_rad=[e*1e-6*math.sqrt(np.linalg.det(np.cov(shell[:,i:i+2],rowvar=False,bias=True))) for i in (0,2)],betatron_projected_covariance_emittances_m_rad=[eps_x,eps_y],particles_sha256=hashlib.sha256((OUT/f'{case}-particles.dat').read_bytes()).hexdigest())
 metadata.append(record)
 for mode in ['prod','smok','zero']:
  stem=f'{case}-{mode}';text=(BEFORE/case/(stem+'.in')).read_text()
  text=text.replace('// Formatting only: numerical values and statement tokens preserved.','// RF update: two60kV gaps;0.6MeV rms energy spread; no jobs submitted.')
  assert text.count('    TUNE0,TUNE1')==1
  text=text.replace('    TUNE0,TUNE1','    RF0,RF1,RFGAP0,RFGAP1,\n    TUNE0,TUNE1')
  data=json.loads((BEFORE/case/(stem+'.json')).read_text())
  steps=math.ceil(1.25*rf_period/DT) if mode=='smok' else data['max_steps']
  text=re.sub(r'MAXSTEPS=\d+',f'MAXSTEPS={steps}',text)
  (d/(stem+'.in')).write_text(text)
  data.update(study='rf-60kv-0p6MeV-20261127',source='4D KV shell; energy-dependent zero-current periodic optics; Gaussian longitudinal position and kinetic-energy spread',relative_energy_spread=.6/300,relative_energy_spread_definition='rms kinetic-energy spread divided by mean kinetic energy',rms_kinetic_energy_spread_MeV=.6,relative_momentum_spread_rms=record['relative_momentum_spread_rms'],energy_spread_cut_sigma=4,energy_seed=20261127,energy_permutation_seed=20261128,particle_file_sha256=record['particles_sha256'],max_steps=steps,nominal_turns=steps*DT/data['reference_period_s'],rf=dict(gap_count=2,voltage_per_gap_V=60000,total_voltage_per_turn_V=120000,frequency_Hz=frequency,harmonic=1,synchronous_phase_rad=0,gap_length_m=.05,field_amplitude_MV_per_m=1.2,azimuths_deg=[25,205],phase_offsets_rad=[-.43673938645020582,-3.5783321236063221],model='VARIABLE_RF_CAVITY; locally validated hard-edge prototype',local_calibration=cal),magnetic_MAX_Y_POWER=5,rf_diagnostic_station_count=2,longitudinal_setting_assumption='User-requested finite energy spread and RF confinement; approximately RF-only matched at sigma_s1.5m. Longitudinal self-fields remain disabled; not a claim of full Zhou reproduction.',smoke_purpose='1.25turns so every particle can traverse both RFgaps' if mode=='smok' else None)
  (d/(stem+'.json')).write_text(json.dumps(data,indent=2)+'\n')
 # Keep launcher unchanged; this preparation does not choose resources or submit dependencies.
 oldreadme=(BEFORE/case/'README.md').read_text()
 note=f'''# {case}: RF inputs prepared, not executed\n\nThe existing input filenames now select two60kV gaps (120kV/turn),0.6MeV rms kinetic-energy spread and the same {e}pi mm mrad KV betatron emittance. Same131072particles,0.02ns,128x128x763 mesh, original charge, FFT2D5 ORIGINAL and PIPEMODE=NONE. Longitudinal self-fields stay off.\n\n- `{stem.replace('-zero','-smok')}.in` is now a1.25turn smoke ({math.ceil(1.25*rf_period/DT)}nominal steps), rather than32startup steps. Both RFgaps have center probes `rf-gap-0.h5`/`rf-gap-1.h5`.\n- Production remains ten turns; zero-current remains the same ten-turn negligible-charge control with identical RF and particle ensemble.\n- `{case}-cof.in` is unchanged and uses the magnetic ring only; it still contains no TRACK/RUN.\n- Existing input/particle/label files were backed up byte-for-byte in `../attic/before-rf-60kv-20261127/`. Completed run outputs were not changed.\n\nNo OPALX or Slurm job was run by this update. The next stage is smoke diagnostics, followed by production only if they pass. RF boundary substeps can change runtime; size the production wall limit after the smoke. The existing executable links and launcher's wall limits are unchanged; no rebuild was performed.\n\nThe two-gap field definitions match the local validated prototype:0.05m hard edges,1.2MV/m,2.734856345MHz and arrival-time-calibrated phases. This is not a fitted claim of Zhou's complete initial6D beam or Gaussian gap map. Metadata and static checks are in `../analysis/rf-input-preparation-20261127.json`. Timing continues to use native timing.dat through direct srun.\n'''
 (d/'README.md').write_text(note)
rootreadme='''# PRAB benchmark: RF inputs prepared, no runs submitted\n\nThe same three active folders emittance-50/,emittance-70/,emittance-90/ and the same input filenames are retained. Tracking inputs now include two60kV RF gaps and0.6MeV rms kinetic-energy spread. Common lattice.in retains the magnetic lattice and defines the locally validated RF prototype; COF rings remain magnetic-only. Shared parent particle files have the same names and now contain the finite-spread, dispersion-aware KV ensembles.\n\nAll three cases retain131072particles,0.02ns,128x128x763 mesh, charge and FFT2D5 ORIGINAL/PIPEMODE NONE (longitudinal self-fields off). Source energy-dependent closed orbit and Twiss parameters preserve the specified geometric betatron emittances; projected beam moments include dispersion.\n\nSmoke inputs cover1.25turns to encounter both RFgaps. Production and negligible-charge controls remain ten turns. No jobs were submitted or OPALX executed. Before production, check smoke particle retention, RF center crossings/phase, longitudinal moments and performance; choose a wall limit from measured RF runtime. Current launchers and binary links were not changed.\n\nInputs remain human readable, CALL ../lattice.in and read ../emittance-XX-particles.dat. Each run still writes into outputs/. Timing uses OPALX timing.dat and direct srun. Analysis remains in analysis/; new source-label arrays append initial delta_E while retaining IDs, source rows, initial s and normalized actions. Eight standard tune stations are unchanged; two RF center probes are added.\n\nPrior inputs, metadata, particles, labels and checksums: attic/before-rf-60kv-20261127/. Completed outputs and historical comparison data are retained. New static provenance: analysis/rf-input-preparation-20261127.json. This input change does not validate the collective RF cases or identify Zhou's exact production6D settings.\n'''
(OUT/'README.md').write_text(rootreadme)
report=dict(status='PREPARED_STATIC_CHECKS_ONLY_NOT_RUN',backup='/flash/project_465002453/2d5-PRAB-PAPER/attic/before-rf-60kv-20261127',count=N,energy_spread_rms_MeV=.6,RF=dict(gaps=2,voltage_V=60000,total_voltage_per_turn_V=120000,frequency_Hz=frequency),smoke_nominal_steps=math.ceil(1.25*rf_period/DT),production_nominal_steps=182825,unchanged=['COF inputs','magnetic element numeric tokens','existing run outputs','launcher and executable links','transverse solver and longitudinalSCoff'],sampling='Original Sobol4KV/initials preserved; independent row-shuffled antithetic Sobol1energy with exact rms.6MeV; energy-dependent orbit and Twiss homology',cases=metadata,local_reference_calibration=cal,simulation_jobs_submitted=False)
(OUT/'analysis/rf-input-preparation-20261127.json').write_text(json.dumps(report,indent=2)+'\n')
(ROOT/'particle-static-checks.csv').write_text(pd.DataFrame(metadata).to_csv(index=False))
print(json.dumps(report,indent=2))
