#!/bin/bash -l
#SBATCH --job-name=prab-master-baseline
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/hierarchy-opt-89288ced6-20261129
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/hierarchy-opt-89288ced6-20261129/logs/run-%j.log
set -euo pipefail
root=$PWD
emittance=${1:?Use 50,70 or90}
mode=${2:-smok}
case "$emittance" in 50|70|90) ;; *) exit 2;; esac
case "$mode" in smok|prod) ;; *) exit 2;; esac
sha256sum --check workflow.sha256
sha256sum --check inputs.sha256
python3 - "$mode" <<'PY'
from pathlib import Path
import hashlib,json,sys
r=Path.cwd();b=json.loads((r/'build-validation.json').read_text());s=json.loads((r/'source-provenance.json').read_text())
assert b['status']=='PASS'and b['source_fingerprint']==s['source_fingerprint']
assert hashlib.sha256((r/'bin/opalx').read_bytes()).hexdigest()==b['binary_sha256']
if sys.argv[1]=='prod':
 d=json.loads((r/'smoke-validation.json').read_text())
 assert d['status']=='PASS'and len(d['cases'])==3 and d['binary_sha256']==b['binary_sha256']
 assert d['source_fingerprint']==s['source_fingerprint']
PY
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
unset OPALX_TEST_PASSIVE_RING_PROBES
case_root="$root/emittance-$emittance"
parent="$case_root/outputs"
mkdir -p "$parent"
for name in lattice.in "emittance-$emittance-particles.dat"; do
    if [ ! -e "$parent/$name" ]; then ln -s "../../$name" "$parent/$name"; fi
done
output="$parent/$mode-${SLURM_JOB_ID:?}"
mkdir "$output"
module list > "$output/modules.txt" 2>&1
scontrol show job "$SLURM_JOB_ID" > "$output/slurm-job.txt"
cd "$output"
executable="$root/bin/opalx"
readlink -f "$executable" > executable-path.txt
sha256sum "$executable" > binary.sha256
cp "$root/build-validation.json" "$root/source-provenance.json" .
cp "$case_root/emittance-$emittance-$mode.in" benchmark.in
cp "$case_root/emittance-$emittance-$mode.json" case.json
ln -s ../../reference-path.dat reference-path.dat
mkdir input-snapshot
cp "$root/lattice.in" "$root/emittance-$emittance-particles.dat" "$case_root/reference-path.dat" "$root/analysis/emittance-$emittance-source-labels.npz" input-snapshot/
cp benchmark.in case.json input-snapshot/
(cd input-snapshot && sha256sum * > SHA256SUMS)
srun --ntasks=2 --gpus-per-task=1 --gpu-bind=map_gpu:0,1 \
 --gres-flags=allow-task-sharing --cpu-bind=cores \
 "$executable" --info 1 --2D5BatchSize 128 benchmark.in > run.log 2> run.stderr
date -u +%FT%TZ > COMPLETED
