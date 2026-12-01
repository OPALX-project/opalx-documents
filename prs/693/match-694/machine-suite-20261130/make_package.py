"""Build portable LaTeX sources, tables, figures and the input-only manual archive."""
from pathlib import Path
import json,shutil,hashlib,zipfile,re,os
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parent/'.cache/matplotlib'))
os.environ.setdefault('XDG_CACHE_HOME',str(Path(__file__).resolve().parent/'.cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;ROOT=Path('/Users/adelmann/git/rings/match-test');PACK=HERE/'manual-package';NOTES=ROOT/'notes'
for s in ('tables','figures'):(NOTES/s).mkdir(parents=True,exist_ok=True)
for name in ('match-examples.tex','match-examples-body.tex'):
 if not(NOTES/name).exists():shutil.copy2(PACK/name,NOTES/name)
rows=json.loads((HERE/'analysis.json').read_text());assert len(rows)==32
order=['dba','ffa-6cell','psi-ring-80','psi-ring-100','injector2-2mev','injector2-5mev','injector2-868p5kev','injector2-870kev']
labels={'dba':'DBA','ffa-6cell':'FFA six-cell','psi-ring-80':'PSI Ring 80','psi-ring-100':'PSI Ring 100','injector2-2mev':'Injector 2, 2 MeV','injector2-5mev':'Injector 2, 5 MeV','injector2-868p5kev':'Injector 2, 868.5 keV','injector2-870kev':'Injector 2, 870 keV'}
short={'dba':'DBA','ffa-6cell':'FFA','psi-ring-80':'Ring 80','psi-ring-100':'Ring 100','injector2-2mev':'Inj. 2 MeV','injector2-5mev':'Inj. 5 MeV'}
def entries(case,mode):return sorted([r for r in rows if r['case']==case and r['mode']==mode],key=lambda r:r['ranks'])
def texrange(v):return f'{min(v):.3f}--{max(v):.3f}'
def table(headers,lines,caption,label):
 return '\\begin{table}[htbp]\n\\centering\\small\n\\begin{tabular}{'+('l'+'r'*(len(headers)-1))+'}\n\\toprule\n'+' & '.join(headers)+' \\\\\n\\midrule\n'+'\n'.join(' & '.join(row)+' \\\\' for row in lines)+'\n\\bottomrule\n\\end{tabular}\n\\caption{'+caption+'}\n\\label{'+label+'}\n\\end{table}\n'
status=[]
for case in order:
 a=entries(case,'zero-current');b=entries(case,'nonzero-current');assert len(a)==len(b)==2
 for pair in (a,b):assert len(set(r['status'] for r in pair))==1
 energy=a[0]['energy_MeV'];current=b[0]['current_A'];n=256 if case=='dba' else 4096
 decode={'complete':'completed','overlap guard':('field overlap' if case=='ffa-6cell' else 'sector boundary'),'unstable modes':'unstable modes'}
 status.append([labels[case],f'{energy:g}',f'{current:g}',str(n),decode[a[0]['status']],decode[b[0]['status']]])
(NOTES/'tables/machine-status.tex').write_text(table(['Case','$E_k$ [MeV]','$I>0$ [A]','$N$','$I=0$','$I>0$'],status,'COF, MATCH and one-turn execution on one and two MPI ranks. Every COF converges. ``Completed'' means all requested stages finish; it does not by itself establish covariance closure. Guarded or unstable cases stop before sampling/tracking.','tab:machine-status'))
tunelines=[]
for case in order:
 zero=entries(case,'zero-current');finite=entries(case,'nonzero-current')
 for pair in (zero,finite):
  for key in ('cof_Qx','cof_Qy','match_nu_x','match_nu_y'):assert pair[0].get(key)==pair[1].get(key)
 fmt=lambda value:'--' if value is None else f'{value:.6f}'
 def fractions(row):
  return f"{row['match_nu_x']:.6f}, {row['match_nu_y']:.6f}" if 'match_nu_x' in row else ('unstable' if row['status']=='unstable modes' else 'rejected')
 tunelines.append([labels[case],fmt(zero[0].get('cof_Qx')),fmt(zero[0].get('cof_Qy')),fractions(zero[0]),fractions(finite[0])])
(NOTES/'tables/tunes.tex').write_text(table(['Case','$Q_{x,0}$','$Q_{y,0}$','$(\\nu_x,\\nu_y)_{I=0}$','$(\\nu_x,\\nu_y)_{I>0}$'],tunelines,'Full zero-current tunes from COF phase winding, and plane-labelled fractional particle tunes from the MATCH maps. Finite-current values use the prescribed currents in Table~\\ref{tab:machine-status}. The fractional values include the sign of the phase rotation; they are not simply the positive-imaginary eigenphases stored in JSON. One- and two-rank results agree before rounding. Unstable branches have no real oscillation tune.','tab:tunes').replace('[htbp]','[H]'))
lines=[];heat=[];heatlabels=[]
for case in order:
 for mode in ('zero-current','nonzero-current'):
  pair=entries(case,mode)
  if pair[0]['status']!='complete':continue
  assert all(r.get('complete_first_return') for r in pair),(case,mode)
  assert all(r.get('finite') and r['particles']==r['unique_ids']==(256 if case=='dba' else 4096) for r in pair)
  values=np.array([r['first_return_rms_ratio'] for r in pair]);dev=100*np.max(np.abs(values-1),axis=0)
  lines.append([short[case],f"{pair[0]['current_A']:g}",texrange([r['initial_target_error'] for r in pair]),texrange([r['first_return_target_error'] for r in pair]),f'{max(dev):.2f}',f"{max(r['max_projected_emittance_drift_percent'] for r in pair):.3f}"])
  heat.append(dev);heatlabels.append(f"{short[case]}, I={pair[0]['current_A']:g} A (N={pair[0]['particles']})")
(NOTES/'tables/covariance.tex').write_text(table(['Case','$I$ [A]','$E(C_0,\\Sigma)$','$E(C_1,\\Sigma)$','RMS [\\%]','$\\Delta\\epsilon$ [\\%]'],lines,'Measured initial and complete first-return section covariances. Error ranges span the one- and two-rank runs. RMS is the largest departure from target RMS over all four coordinates; $\\Delta\\epsilon$ is the largest absolute relative change in either projected plane emittance from the initial sample. Both maxima include both rank counts. DBA uses 256 particles; other completed cases use 4,096.','tab:covariance'))
plt.rcParams.update({'font.family':'serif','font.size':10,'pdf.fonttype':42,'ps.fonttype':42})
fig,ax=plt.subplots(figsize=(8.5,4.6),layout='constrained');data=np.array(heat)
mesh=ax.pcolormesh(np.arange(5),np.arange(len(heat)+1),data,cmap='YlOrRd',vmin=0,vmax=max(4,float(data.max())),edgecolors='white',linewidth=1)
ax.set(xticks=np.arange(4)+.5,xticklabels=['$x$','$u_x$','$y$','$u_y$'],yticks=np.arange(len(heat))+.5,yticklabels=heatlabels);ax.invert_yaxis();ax.tick_params(length=0)
for i in range(data.shape[0]):
 for j in range(4):ax.text(j+.5,i+.5,f'{data[i,j]:.2f}',ha='center',va='center',color='white' if data[i,j]>.65*data.max() else 'black',fontsize=9)
fig.colorbar(mesh,ax=ax,label='Largest RMS departure [%]');fig.savefig(NOTES/'figures/rms-departures.pdf');plt.close(fig)
convergence=[]
for case in ('dba','injector2-2mev','injector2-5mev'):
 base=entries(case,'nonzero-current')[0];c=np.array(base['target_covariance']);scale=np.sqrt(np.outer(c.diagonal(),c.diagonal()));errs={}
 for j in json.loads((HERE/'map-convergence-results.json').read_text()):
  if j['case']!=case:continue
  assert j['exit_code']==0
  m=json.loads((Path(j['directory'])/'nonzero-current-match.json').read_text());errs[j['variant']]=float(np.linalg.norm((np.array(m['covariance'])-c)/scale)/2)
 convergence.append([short[case],*(f"{errs[v]:.2e}" for v in ('fd-half','ns-double','cof-dt-half'))])
(NOTES/'tables/convergence.tex').write_text(table(['Case','FD amplitudes /2','NS 16 to 32','COF DT /2'],convergence,'Changes in the finite-current matched covariance, measured with the same scaled norm as $E$, relative to the stated inputs. These checks concern map construction and splitting; they do not establish particle-tracking or population-scale convergence. No acceptance thresholds are changed.','tab:convergence'))
# Controlled DBA comparison: same N, seed, fields and matching, policy changed only.
controls=[]
for mode in ('zero-current','nonzero-current'):
 for rank in (1,2):
  base=HERE/'fixed-dba-same-population'/f'dba-{mode}-np{rank}-turns2';d=base/'dba';m=json.loads((d/f'{mode}-match.json').read_text());target=np.array(m['covariance'])
  import h5py
  period=json.loads((d/f'{mode}-cof.json').read_text())['orbits'][0]['diagnostics']['return_duration_s']
  with h5py.File(d/f'{mode}-section.h5')as f:
   cols={k:np.concatenate([g[k][:] for g in f.values()]) for k in ('x','y','z','px','py','pz','time','id')}
  mask=(cols['time']>.5*period)&(cols['time']<1.5*period);assert mask.sum()==256 and len(np.unique(cols['id'][mask]))==256
  a=np.array(m['source']['laboratory_to_section_rotation']);origin=np.array(m['source']['section_origin_m']);r=(np.array([cols[k][mask] for k in ('x','y','z')]).T-origin)@a.T;u=np.array([cols[k][mask] for k in ('px','py','pz')]).T@a.T
  q=np.column_stack((r[:,0],u[:,0],r[:,1],u[:,1]));c=np.cov(q,rowvar=False,ddof=0);err=np.linalg.norm((c-target)/np.sqrt(np.outer(target.diagonal(),target.diagonal())))/2
  default=next(j for j in entries('dba',mode) if j['ranks']==rank)
  # Printed initial covariance must be identical before policy-dependent tracking.
  log=(base/'run.log').read_text();pat=r'Cov Matrix :\s*\n((?:[^\n]*\* (?:[-+\d.eE]+\s+){5}[-+\d.eE]+\s*\n){6})'
  import re
  initial=re.search(pat,log)[1];defaultlog=(HERE/'default-dba'/default['tag']/'run.log').read_text();original=re.search(pat,defaultlog)[1]
  vals=lambda s:np.array([[float(v) for v in line.split('* ')[-1].split()]for line in s.strip().splitlines()])
  assert np.array_equal(vals(initial),vals(original))
  controls.append({'mode':mode,'ranks':rank,'fixed_step_error':float(err),'default_error':default['first_return_target_error']})
(HERE/'dba-policy-control.json').write_text(json.dumps(controls,indent=2)+'\n')
low=min(r['fixed_step_error'] for r in controls);high=max(r['fixed_step_error'] for r in controls)
(NOTES/'tables/dba-control.tex').write_text('The DBA fixed-step control uses the same 256 particles, seed, fields and MATCH settings as the default-refinement example; the printed initial covariance is identical within each rank count. Nevertheless, the first-return covariance error is '+f'{low:.1f}--{high:.1f}'+', far above the default-refinement values in Table~\\ref{tab:covariance}. All particles can remain in the aperture while the covariance is wrong. Thus the fixed-step control is retained as a failed-accuracy diagnostic, not offered as a validated DBA example. The earlier 4,096-particle fixed-step trial shows the same failure. This comparison does not supply a tracking-DT convergence study or a scalable default-refinement benchmark.\n')
# Copy only selected input pairs and maps, keeping the download free of scripts/logs.
for case in order:
 dest=PACK/'inputs'/case;dest.mkdir(parents=True,exist_ok=True)
 for mode in ('zero-current','nonzero-current'):shutil.copy2(ROOT/case/(mode+'.in'),dest/(mode+'.in'))
(PACK/'inputs/fieldmap').mkdir(exist_ok=True)
for f in (ROOT/'fieldmap').iterdir():
 if f.is_file():shutil.copy2(f,PACK/'inputs/fieldmap'/f.name)
for f in NOTES.rglob('*'):
 if f.is_file():dest=PACK/f.relative_to(NOTES);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
shutil.copy2(HERE/'results.csv',PACK/'results.csv');shutil.copy2(HERE/'analysis.json',PACK/'analysis.json')
shutil.copy2(HERE/'tunes.csv',PACK/'tunes.csv')
manifest={str(f.relative_to(PACK/'inputs')):hashlib.sha256(f.read_bytes()).hexdigest() for f in (PACK/'inputs').rglob('*') if f.is_file()}
(PACK/'inputs-sha256.json').write_text(json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(PACK/'match-examples-inputs.zip','w',zipfile.ZIP_DEFLATED)as z:
 for f in sorted((PACK/'inputs').rglob('*')):
  if f.is_file():z.write(f,str(f.relative_to(PACK)))
 z.write(PACK/'inputs-sha256.json','inputs-sha256.json')
(PACK/'package-index.txt').write_text('''Canonical LaTeX source: /Users/adelmann/git/rings/match-test/notes/
Canonical input pairs: /Users/adelmann/git/rings/match-test/<machine>/zero-current.in and nonzero-current.in
Maps: /Users/adelmann/git/rings/match-test/fieldmap/ (unchanged original files).
This directory is a generated staging package for later manual publication.

Upload PDF, input archive and results.csv to opalx-documents/reports/2026/match-examples/.
Keep the LaTeX body, wrapper, generated tables and figures together for rebuilding.
The archive contains only 16 input files, two field maps and their hash manifest.
The optional dba-kv-tune-scan.zip adds ten COF/MATCH-only current/NS inputs.
tunes.csv reports COF full tunes and plane-labelled MATCH fractional tunes for
all 32 main runs, including unavailable/rejected cases. dba-kv-comparison.csv
records all 20 supplemental scan runs. reference/ contains the independent
historical C++ KV oracle and its rebuild instructions (no OPALX link).
Upload these optional tune assets together with the updated note and source archive.
No Python scripts, generated run data or absolute user paths are needed inside the archive.
manual-page.qmd is a proposed experimental user-page scaffold using documents-base-url metadata.
After review, install it in opalx-manual, register navigation/resources as appropriate,
register document assets/hashes in the documents repository and validate/render the manual.
No upload, manual edit, commit or push has been performed here.

Input origins: existing match-test and dba-kv lattices; FFA School six-cell reconstruction;
PSI Ring S03AV sector map and Injector 2 ZYKL9Z.NAR full-azimuth map.
The evidence/provenance.json records the map hashes and tested OPALX revision.
''')
print('Prepared portable manual package and canonical LaTeX sources:',PACK)
