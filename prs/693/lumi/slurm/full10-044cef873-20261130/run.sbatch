#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/full10-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/full10-044cef873-20261130/logs/production-%j.log
set -euo pipefail
root=$PWD
emittance=${1:?emittance required}
case "$emittance" in 50|70|90) ;; *) exit 2;; esac
sha256sum --check inputs.sha256 > "logs/input-check-${SLURM_JOB_ID}.log"
python3 - <<'CHECK'
from pathlib import Path
import json,hashlib
r=Path.cwd();q=json.loads((r/'baseline-request.json').read_text());b=json.loads((r/'build-validation.json').read_text());s=json.loads((r/'launch-smoke-validation.json').read_text())
assert b['status']==s['status']=='PASS'
assert b['binary_sha256']==s['binary_sha256']==q['binary_sha256']==hashlib.sha256((r/'bin/opalx').read_bytes()).hexdigest()
CHECK
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
unset OPALX_TEST_PASSIVE_RING_PROBES
case_root="$root/emittance-$emittance"
output="$case_root/outputs/prod-${SLURM_JOB_ID:?}"
mkdir "$output"
module list > "$output/modules.txt" 2>&1
scontrol show job "$SLURM_JOB_ID" > "$output/slurm-job.txt"
cd "$output"
executable="$root/bin/opalx"
readlink -f "$executable" > executable-path.txt
sha256sum "$executable" > binary.sha256
cp "$root/build-validation.json" "$root/source-provenance.json" .
cp "$case_root/emittance-$emittance-prod.in" benchmark.in
cp "$case_root/emittance-$emittance-prod.json" case.json
ln -s ../../reference-path.dat reference-path.dat
mkdir input-snapshot
cp "$root/lattice.in" "$root/emittance-$emittance-particles.dat" "$case_root/reference-path.dat" "$root/analysis/emittance-$emittance-source-labels.npz" input-snapshot/
cp benchmark.in case.json input-snapshot/
(cd input-snapshot && sha256sum * > SHA256SUMS)
printf 'OPALX_PROFILE_EXTERNAL_FIELDS=0\nOPALX_PROFILE_TRACKING=0\n' > profiling-environment.txt
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 \
 --gres-flags=allow-task-sharing --cpu-bind=cores \
 "$executable" --info 1 --2D5BatchSize 128 benchmark.in > run.log 2> run.stderr
date -u +%FT%TZ > COMPLETED
