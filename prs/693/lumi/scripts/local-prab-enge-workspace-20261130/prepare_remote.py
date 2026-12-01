"""Prepare a tiny verified overlay, build/test and dependent short profile."""
from pathlib import Path
import json,hashlib,shutil,subprocess
L=Path(__file__).resolve().parent;repo=L.parent.parent
assert json.loads((L/'local-test-results.json').read_text())['status']=='PASS'
R='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-workspace-044cef873-20261130'
files={};overlay={};before={}
for n in ['src/AbsBeamline/EndFieldModel/Enge-inl.icc','unit_tests/AbsBeamline/EndFieldModel/TestEnge.cpp','unit_tests/AbsBeamline/EndFieldModel/EngeRecurrence.md']:
 files['overlay/'+n]=(repo/n).read_text();overlay[n]=hashlib.sha256((repo/n).read_bytes()).hexdigest();before[n]=hashlib.sha256((L/'before'/Path(n).name).read_bytes()).hexdigest()
files['overlay.json']=json.dumps(overlay,indent=2)+'\n';files['before-sha256.json']=json.dumps(before,indent=2)+'\n'
for n in ['local-test-results.json','profile_runner.py']:files[n]=(L/n).read_text()
P=L.parent/'prab-tracker-opt-20261130/lumi'
for n in ['configure.sh','verify_dependencies.py','dependency-requirements.json']:
 files[n]=(P/n).read_text().replace('tracker-opt-89288ced6-20261130','enge-workspace-044cef873-20261130')
files['publish_build.py']='''from pathlib import Path
import json,hashlib,shutil,re,os
R=Path(__file__).resolve().parent;rows=[]
assert json.loads((R/'local-test-results.json').read_text())['status']=='PASS'
for f in sorted((R/'build-validation').iterdir()):
 s=(f/'run.log').read_text();n=int(re.search(r'-n([124])$',f.name)[1]);counts=re.findall(r'\\[=+\\]\\s+(\\d+) tests? from .*? ran\\.',s)
 assert len(counts)==n and '[  PASSED  ]'in s and not re.search(r'\\[\\s*FAILED\\s*\\]',s),str(f)
 rows.append(dict(test=f.name,ranks=n,tests_per_rank=max(map(int,counts))))
assert len(rows)==13
binary=next(p for p in [R/'build/bin/opalx',R/'build/src/opalx']if p.is_file());dest=R/'bin/candidate';shutil.copy2(binary,dest);dest.chmod(0o750)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
q=json.loads((R/'request.json').read_text());q['binaries']['candidate']=sha(dest);(R/'request.json').write_text(json.dumps(q,indent=2)+'\\n')
report=dict(status='PASS',job=os.environ['SLURM_JOB_ID'],tests=rows,binary_sha256=sha(dest),source_fingerprint=json.loads((R/'source-provenance.json').read_text())['source_fingerprint'])
(R/'build-validation.json').write_text(json.dumps(report,indent=2)+'\\n');print(json.dumps(report),flush=True)
'''
header='''#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
'''
files['build.sbatch']=header+'''#SBATCH --job-name=prab-enge-workspace-build
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=4
#SBATCH --mem=100G
#SBATCH --time=00:30:00
#SBATCH --chdir=ROOT
#SBATCH --output=ROOT/logs/build-%j.log
set -euo pipefail
sha256sum --check workflow.sha256 > logs/workflow-check-${SLURM_JOB_ID}.log
sha256sum --check source-files.sha256 > logs/source-check-${SLURM_JOB_ID}.log
python3 verify_dependencies.py
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
module list > logs/modules-${SLURM_JOB_ID}.txt 2>&1
bash configure.sh > logs/configure-${SLURM_JOB_ID}.log 2>&1
cmake --build build --target opalx_exe TestEnge TestAsymmetricEnge TestScalingFFAMagnet TestDeviceExternalField TestFFT2D5Parallel --parallel 12 > logs/compile-${SLURM_JOB_ID}.log 2>&1
root=$PWD
for ranks in 1 2 4; do
 targets=(TestEnge TestAsymmetricEnge TestScalingFFAMagnet TestFFT2D5Parallel)
 if [ "$ranks" = 1 ]; then targets+=(TestDeviceExternalField); fi
 for target in "${targets[@]}"; do
  case "$target" in
   TestEnge|TestAsymmetricEnge) binary="$root/build/unit_tests/AbsBeamline/EndFieldModel/$target" ;;
   TestScalingFFAMagnet) binary="$root/build/unit_tests/AbsBeamline/$target" ;;
   TestDeviceExternalField) binary="$root/build/unit_tests/Algorithms/$target" ;;
   TestFFT2D5Parallel) binary="$root/build/unit_tests/SpaceCharge/$target" ;;
  esac
  if [ -x "$root/build/bin/$target" ]; then binary="$root/build/bin/$target"; fi
  folder="$root/build-validation/$target-n$ranks";mkdir -p "$folder"
  (cd "$folder" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores "$binary" > run.log 2>&1)
 done
done
sha256sum --check source-files.sha256 > logs/source-check-after-${SLURM_JOB_ID}.log
python3 publish_build.py
'''
files['profile.sbatch']=header+'''#SBATCH --job-name=prab-enge-workspace-50
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:08:00
#SBATCH --chdir=ROOT
#SBATCH --output=ROOT/logs/profile-%j.log
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
unset OPALX_TEST_PASSIVE_RING_PROBES KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY
sha256sum --check workflow.sha256 > logs/profile-workflow-${SLURM_JOB_ID}.log
scontrol show job "$SLURM_JOB_ID" > logs/job-${SLURM_JOB_ID}.txt
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --gres-flags=allow-task-sharing --cpu-bind=cores python3 profile_runner.py
'''
for n in ['build.sbatch','profile.sbatch']:files[n]=files[n].replace('ROOT',R)
remote='''from pathlib import Path
import json,hashlib,shutil,subprocess,fcntl
R=Path(ROOT);B=R.parent/'tracker-opt-89288ced6-20261130';H=R.parent/'gpu-hw-044cef873-20261130'
R.mkdir(exist_ok=True);lock=(R/'submission.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
if(R/'jobs.json').exists():print('JOBS='+ (R/'jobs.json').read_text());raise SystemExit(0)
assert not(R/'src').exists(),'Existing partial campaign: inspect before retry'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
parent=json.loads((B/'baseline-request.json').read_text());base=json.loads((H/'request.json').read_text());assert parent['source_fingerprint']==base['source_fingerprint'];assert sha(H/'bin/opalx')==base['binary_sha256']
for n,s in FILES.items():p=R/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
for n,h in json.loads((R/'before-sha256.json').read_text()).items():assert sha(B/'src'/n)==h,n
shutil.copytree(B/'src',R/'src');(R/'deps').symlink_to(B/'deps',target_is_directory=True)
shutil.copyfile(B/'dependency-provenance.json',R/'dependency-provenance.json')
shutil.copyfile(B/'source-files.sha256',R/'parent-source-files.sha256')
subprocess.run(['sha256sum','--check','parent-source-files.sha256'],cwd=str(R),stdout=subprocess.DEVNULL,check=True)
manifest={n:h for h,n in [line.split('  ',1) for line in(R/'parent-source-files.sha256').read_text().splitlines()]}
for n,h in json.loads((R/'overlay.json').read_text()).items():assert sha(R/'overlay'/n)==h;shutil.copyfile(R/'overlay'/n,R/'src'/n);manifest['src/'+n]=h
text=''.join('%s  %s\\n'%(h,n)for n,h in sorted(manifest.items()));(R/'source-files.sha256').write_text(text)
provenance=dict(parent_source_fingerprint=base['source_fingerprint'],source_fingerprint=hashlib.sha256(text.encode()).hexdigest(),overlay=json.loads((R/'overlay.json').read_text()),description='One recurrence workspace plus saved first-edge derivative prefix; no arithmetic or input change')
(R/'source-provenance.json').write_text(json.dumps(provenance,indent=2)+'\\n')
for name in ['logs','bin','build-validation','emittance-50/outputs']:(R/name).mkdir(parents=True,exist_ok=True)
for n,h in base['inputs'].items():assert sha(H/n)==h,n;p=R/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(H/n,p)
shutil.copy2(H/'bin/opalx',R/'bin/baseline')
for n in ['lattice.in','emittance-50-particles.dat']:(R/'emittance-50/outputs'/n).symlink_to('../../'+n)
request=dict(inputs=base['inputs'],parent_binary_sha256=base['binary_sha256'],binaries=dict(baseline=base['binary_sha256']),source_fingerprint=provenance['source_fingerprint'],baseline_root=str(H),steps=512,counter_steps=128)
(R/'request.json').write_text(json.dumps(request,indent=2)+'\\n');(R/'inputs.sha256').write_text(''.join('%s  %s\\n'%(h,n)for n,h in sorted(base['inputs'].items())))
(R/'workflow.sha256').write_text(''.join('%s  %s\\n'%(sha(R/n),n)for n in sorted(FILES)))
subprocess.run(['python3','verify_dependencies.py'],cwd=str(R),check=True)
build=subprocess.check_output(['sbatch','--parsable',str(R/'build.sbatch')],universal_newlines=True).strip().split(';')[0];assert build.isdigit();jobs=dict(root=str(R),build_job=build,source_fingerprint=provenance['source_fingerprint']);(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\\n')
profile=subprocess.check_output(['sbatch','--parsable','--dependency=afterok:'+build,str(R/'profile.sbatch')],universal_newlines=True).strip().split(';')[0];assert profile.isdigit();jobs['profile_job']=profile;(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\\n');print('JOBS='+json.dumps(jobs),flush=True)
'''.replace('ROOT',repr(R)).replace('FILES',repr(files))
(L/'staging-code.py').write_text(remote)
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=remote,text=True,capture_output=True,timeout=180)
(L/'submission.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-2000:],flush=True);print(p.stderr[-1000:],flush=True);p.check_returncode()
j=json.loads(next(line[5:]for line in p.stdout.splitlines()if line.startswith('JOBS=')));(L/'jobs.json').write_text(json.dumps(j,indent=2)+'\n')
