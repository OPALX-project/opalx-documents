#!/bin/bash -l
#SBATCH --job-name=prab-two-gpu-naff
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn10-gpu2-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn10-gpu2-044cef873-20261130/logs/two-gpu-naff-%j.log
set -euo pipefail
sha256sum --check two-gpu-naff-workflow.sha256
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="$PWD/postprocess-helpers:$base/naff-dba-deps:$base/naff-python311-deps:$PWD/analysis"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
export MPLCONFIGDIR="/tmp/prab-gpu2-naff-$SLURM_JOB_ID" XDG_CACHE_HOME="/tmp/prab-gpu2-cache-$SLURM_JOB_ID" NUMBA_CACHE_DIR="/tmp/prab-gpu2-numba-$SLURM_JOB_ID"
python analyse_two_gpu.py
