#!/bin/bash -l
#SBATCH --job-name=pr693-naff10
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=24G
#SBATCH --time=02:00:00
set -euo pipefail
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
export PYTHONPATH="$base/analysis:$base/analysis/naff-dba-deps:$base/analysis/naff-python311-deps"
export MPLCONFIGDIR="/tmp/prab-naff-${SLURM_JOB_ID}"
export XDG_CACHE_HOME="/tmp/prab-naff-cache-${SLURM_JOB_ID}"
export NUMBA_CACHE_DIR="/tmp/prab-naff-numba-${SLURM_JOB_ID}"
srun --ntasks=1 --cpu-bind=cores python "$base/analysis/analyze_naff_full10.py"
