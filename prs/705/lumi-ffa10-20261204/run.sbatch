#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-ffa90-10t
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/logs/production-%j.log
set -euo pipefail
root=$PWD
test -f BUILD_AND_SMOKE_PASS
sha256sum --check binary.sha256
(cd input-snapshot && sha256sum --check SHA256SUMS)
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
unset OPALX_TEST_PASSIVE_RING_PROBES
module load cray-python/3.11.7
PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps python check_startup.py
module list > run/modules.txt 2>&1
scontrol show job "$SLURM_JOB_ID" > run/slurm-job.txt
cd run
cp ../binary.sha256 .
date -u +%FT%TZ > STARTED
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --cpu-bind=cores \
 "$root/bin/opalx" --info 1 --2D5BatchSize 128 benchmark.in > run.log 2>run.stderr
date -u +%FT%TZ > COMPLETED
