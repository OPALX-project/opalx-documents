#!/bin/bash -l
#SBATCH --job-name=pr705-ffa90-naff
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=32G
#SBATCH --time=00:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/logs/analysis-%j.log
set -euo pipefail
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="$base:$base/naff-dba-deps:$base/naff-python311-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
export MPLCONFIGDIR="/tmp/pr705-naff-$SLURM_JOB_ID" XDG_CACHE_HOME="/tmp/pr705-cache-$SLURM_JOB_ID" NUMBA_CACHE_DIR="/tmp/pr705-numba-$SLURM_JOB_ID"
python analyze_run.py
