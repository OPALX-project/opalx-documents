"""Stage only verified changes over the immutable current baseline; submit build/profile."""
from pathlib import Path
import hashlib
import json
import subprocess

L = Path(__file__).resolve().parent
REPO = L.parent.parent
PARENT = L.parent / "prab-frame-transform-20261130"
REMOTE = "/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/candidate-buffer-reuse-20261201"
BASE = "/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/frame-transform-20261130"
assert json.loads((L / "local-test-results.json").read_text())["status"] == "PASS"
files = {}
before = json.loads((L / "before-sha256.json").read_text())
overlay = {}
SOURCE = L / "evidence/overlay" if (L / "evidence/overlay").is_dir() else REPO
for name in before:
    files["overlay/" + name] = (SOURCE / name).read_text()
    overlay[name] = hashlib.sha256((SOURCE / name).read_bytes()).hexdigest()
(L / "changed-files.json").write_text(json.dumps(overlay, indent=2) + "\n")
files["overlay.json"] = json.dumps(overlay, indent=2) + "\n"
files["before-sha256.json"] = json.dumps(before, indent=2) + "\n"
files["local-test-results.json"] = (L / "local-test-results.json").read_text()
files["profile_runner.py"] = (PARENT / "evidence/profile_runner.py").read_text().replace("Enge|ScalingFFAMagnet|ParallelTracker", "CandidateSelection|Enge|ScalingFFAMagnet|ParallelTracker")
for name in ["configure.sh", "verify_dependencies.py", "dependency-requirements.json"]:
    files[name] = (PARENT / "evidence" / name).read_text().replace(BASE, REMOTE)
files["publish_build.py"] = '''from pathlib import Path
import hashlib,json,re,os,shutil
R=Path(__file__).resolve().parent;rows=[]
for f in sorted((R/'build-validation').iterdir()):
 text=(f/'run.log').read_text();n=int(re.search(r'-n([124])$',f.name)[1]);counts=re.findall(r'\\[=+\\]\\s+(\\d+) tests? from .*? ran\\.',text)
 assert len(counts)==n and '[  PASSED  ]' in text and not re.search(r'\\[\\s*FAILED\\s*\\]',text),str(f)
 rows.append(dict(test=f.name,ranks=n,tests_per_rank=max(map(int,counts))))
assert len(rows)==23
p=next(p for p in [R/'build/bin/opalx',R/'build/src/opalx']if p.is_file());d=R/'bin/candidate';shutil.copy2(p,d);d.chmod(0o750)
h=hashlib.sha256(d.read_bytes()).hexdigest();q=json.loads((R/'request.json').read_text());q['binaries']['candidate']=h;(R/'request.json').write_text(json.dumps(q,indent=2)+'\\n')
x=dict(status='PASS',job=os.environ['SLURM_JOB_ID'],tests=rows,binary_sha256=h,source_fingerprint=q['source_fingerprint']);(R/'build-validation.json').write_text(json.dumps(x,indent=2)+'\\n');print(json.dumps(x),flush=True)
'''
files["build.sbatch"] = '''#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=prab-candidate-buffers-build
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=4
#SBATCH --mem=100G
#SBATCH --time=00:30:00
#SBATCH --chdir=ROOT
#SBATCH --output=ROOT/logs/build-%j.log
set -euo pipefail
sha256sum --check workflow.sha256 > logs/workflow-${SLURM_JOB_ID}.log
sha256sum --check source-files.sha256 > logs/source-${SLURM_JOB_ID}.log
python3 verify_dependencies.py
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
module list > logs/modules-${SLURM_JOB_ID}.txt 2>&1
bash configure.sh > logs/configure-${SLURM_JOB_ID}.log 2>&1
targets=(TestEnge TestAsymmetricEnge TestScalingFFAMagnet TestFFT2D5Parallel TestDeviceExternalField TestVariableRFCavity TestCoordinateSystemTrafo TestBorisMidpoint TestPassiveRingProbe)
cmake --build build --target opalx_exe "${targets[@]}" --parallel 12 > logs/compile-${SLURM_JOB_ID}.log 2>&1
root=$PWD
for ranks in 1 2 4; do
 tests=(TestEnge TestAsymmetricEnge TestScalingFFAMagnet TestFFT2D5Parallel TestDeviceExternalField TestVariableRFCavity TestCoordinateSystemTrafo)
 if [ "$ranks" = 1 ]; then tests+=(TestBorisMidpoint TestPassiveRingProbe); fi
 for target in "${tests[@]}"; do
  case "$target" in
   TestEnge|TestAsymmetricEnge) binary="$root/build/unit_tests/AbsBeamline/EndFieldModel/$target" ;;
   TestScalingFFAMagnet|TestVariableRFCavity) binary="$root/build/unit_tests/AbsBeamline/$target" ;;
   TestFFT2D5Parallel) binary="$root/build/unit_tests/SpaceCharge/$target" ;;
   *) binary="$root/build/unit_tests/Algorithms/$target" ;;
  esac
  if [ -x "$root/build/bin/$target" ]; then binary="$root/build/bin/$target"; fi
  folder="$root/build-validation/$target-n$ranks";mkdir -p "$folder"
  (cd "$folder" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores "$binary" > run.log 2>&1)
 done
done
sha256sum --check source-files.sha256 > logs/source-after-${SLURM_JOB_ID}.log
python3 publish_build.py
'''.replace("ROOT", REMOTE)
files["profile.sbatch"] = (PARENT / "evidence/profile.sbatch").read_text().replace(BASE, REMOTE).replace("prab-enge-workspace-50", "prab-candidate-buffers-50").replace("prab-frame-50", "prab-candidate-buffers-50")

remote = '''from pathlib import Path
import json,hashlib,shutil,subprocess,fcntl
R=Path(REMOTE);B=Path(BASE);R.mkdir(exist_ok=True)
lock=(R/'submission.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
if (R/'jobs.json').exists():print('JOBS='+ (R/'jobs.json').read_text());raise SystemExit(0)
assert not (R/'src').exists(),'Inspect partial staging before retry'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=json.loads((B/'request.json').read_text());assert base['binaries']['candidate']=='03df3c129e5091e0e7499ab2f70af7e6736bd35db1132671bb43db44ccc6d5b8'
assert sha(B/'bin/candidate')==base['binaries']['candidate']
for n,h in BEFORE.items():assert sha(B/'src'/n)==h,n
subprocess.run(['sha256sum','--check','source-files.sha256'],cwd=str(B),stdout=subprocess.DEVNULL,check=True)
for n,s in FILES.items():p=R/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
shutil.copytree(B/'src',R/'src');(R/'deps').symlink_to(B/'deps',target_is_directory=True)
shutil.copyfile(B/'dependency-provenance.json',R/'dependency-provenance.json')
manifest={n:h for h,n in [line.split('  ',1)for line in (B/'source-files.sha256').read_text().splitlines()]}
for n,h in OVERLAY.items():assert sha(R/'overlay'/n)==h;shutil.copyfile(R/'overlay'/n,R/'src'/n);manifest['src/'+n]=h
text=''.join('%s  %s\\n'%(h,n)for n,h in sorted(manifest.items()));(R/'source-files.sha256').write_text(text)
fingerprint=hashlib.sha256(text.encode()).hexdigest()
(R/'source-provenance.json').write_text(json.dumps(dict(parent_source_fingerprint=base['source_fingerprint'],source_fingerprint=fingerprint,overlay=OVERLAY,description='Original particle-wise selection with retained flag buffers; no input changes'),indent=2)+'\\n')
for n in ['logs','bin','build-validation','emittance-50/outputs']:(R/n).mkdir(parents=True,exist_ok=True)
for n,h in base['inputs'].items():assert sha(B/n)==h;p=R/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(B/n,p)
shutil.copy2(B/'bin/candidate',R/'bin/baseline')
for n in ['lattice.in','emittance-50-particles.dat']:(R/'emittance-50/outputs'/n).symlink_to('../../'+n)
q=dict(inputs=base['inputs'],parent_binary_sha256=base['binaries']['candidate'],binaries=dict(baseline=base['binaries']['candidate']),source_fingerprint=fingerprint,baseline_root=str(B),steps=512,counter_steps=128)
(R/'request.json').write_text(json.dumps(q,indent=2)+'\\n');(R/'inputs.sha256').write_text(''.join('%s  %s\\n'%(h,n)for n,h in sorted(base['inputs'].items())))
(R/'workflow.sha256').write_text(''.join('%s  %s\\n'%(sha(R/n),n)for n in sorted(FILES)))
subprocess.run(['python3','verify_dependencies.py'],cwd=str(R),check=True)
build=subprocess.check_output(['sbatch','--parsable',str(R/'build.sbatch')],universal_newlines=True).strip().split(';')[0];assert build.isdigit()
j=dict(root=str(R),build_job=build,source_fingerprint=fingerprint);(R/'jobs.json').write_text(json.dumps(j,indent=2)+'\\n')
profile=subprocess.check_output(['sbatch','--parsable','--dependency=afterok:'+build,str(R/'profile.sbatch')],universal_newlines=True).strip().split(';')[0];assert profile.isdigit();j['profile_job']=profile
(R/'jobs.json').write_text(json.dumps(j,indent=2)+'\\n');print('JOBS='+json.dumps(j),flush=True)
'''.replace("REMOTE", repr(REMOTE)).replace("BASE", repr(BASE)).replace("BEFORE", repr(before)).replace("OVERLAY", repr(overlay)).replace("FILES", repr(files))
(L / "staging-code.py").write_text(remote)
p = subprocess.run(["ssh", "-o", "ControlPath=none", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "lumi", "python3 -"], input=remote, text=True, capture_output=True, timeout=180)
(L / "submission.log").write_text(p.stdout + "\nSTDERR\n" + p.stderr)
print(p.stdout[-2500:], flush=True)
print(p.stderr[-1000:], flush=True)
p.check_returncode()
j = json.loads(next(line[5:] for line in p.stdout.splitlines() if line.startswith("JOBS=")))
(L / "jobs.json").write_text(json.dumps(j, indent=2) + "\n")
