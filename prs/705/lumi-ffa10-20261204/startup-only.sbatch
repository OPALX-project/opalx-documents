#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-startup
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=64G
#SBATCH --time=00:15:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/logs/startup-%j.log
set -euo pipefail
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
root=$PWD
sha256sum --check binary.sha256
grep -q '\[  PASSED  \] 17 tests.' tests/TestFFT2D5Algorithm-np1/run.log
grep -q '\[  PASSED  \] 12 tests.' tests/TestSliceGrid-np1/run.log
grep -q '\[  PASSED  \] 9 tests.' tests/TestSlicePoisson-np1/run.log
grep -q '\[  PASSED  \] 1 test.' tests/TestFFT2D5Parallel-np2/run.log
python3 check_reference_warning.py
python3 prepare_run.py
for ranks in 1 2; do
 mkdir -p "smoke-np$ranks"
 cp input-snapshot/reference-path.dat "smoke-np$ranks/reference-path.dat"
 sed 's/MAXSTEPS=182825/MAXSTEPS=10/' input-snapshot/benchmark.in > "smoke-np$ranks/smoke.in"
 (cd "smoke-np$ranks" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores "$root/bin/opalx" --info 1 --2D5BatchSize 128 smoke.in > run.log 2>run.stderr)
done
module load cray-python/3.11.7
PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps python check_startup.py
sha256sum --check binary.sha256
date -u +%FT%TZ > BUILD_AND_SMOKE_PASS
