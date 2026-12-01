from pathlib import Path
import subprocess,json
R=Path(__file__).resolve().parent
code='''from pathlib import Path
import json,subprocess
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/whole-profile-89288ced6-20261130')
j=json.loads((r/'jobs.json').read_text());assert j['clean_job']==24150283
for n in ['lattice.in','emittance-50-particles.dat']:assert(r/'emittance-50/outputs'/n).resolve()==(r/n).resolve()
assert json.loads((r/'build-validation.json').read_text())['status']=='PASS'
job=subprocess.check_output(['sbatch','--parsable','--export=ALL,PROFILE_MODE=0',str(r/'run.sbatch')],universal_newlines=True).strip();assert job.isdigit()
j['previous_clean_job']=j['clean_job'];j['clean_job']=int(job);j['clean_retry_reason']='Initial concurrent launch symlink race before OPALX started; links verified ready; same executable and inputs.'
(r/'jobs.json').write_text(json.dumps(j,indent=2)+'\\n');print('JOBS='+json.dumps(j))
'''
p=subprocess.run(['ssh','-o','ControlPath=/tmp/prab-whole-profile-%C','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=55,check=True)
(R/'clean-retry.log').write_text(p.stdout+'\n'+p.stderr);line=[x for x in p.stdout.splitlines()if x.startswith('JOBS=')][-1]
d=json.loads(line[5:]);(R/'jobs.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
