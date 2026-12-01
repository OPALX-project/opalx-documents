#!/bin/bash -l
#SBATCH --job-name=prab-pipeline
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=24G
#SBATCH --time=00:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/master-89288ced6-20261129
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/master-89288ced6-20261129/logs/gate-%j.log
set -euo pipefail
sha256sum --check pipeline.sha256
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="$PWD/postprocess-helpers:$base/naff-dba-deps:$base/naff-python311-deps:$PWD/analysis"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
export MPLCONFIGDIR="/tmp/prab-baseline-analysis-$SLURM_JOB_ID"
export XDG_CACHE_HOME="/tmp/prab-baseline-cache-$SLURM_JOB_ID"
export NUMBA_CACHE_DIR="/tmp/prab-baseline-numba-$SLURM_JOB_ID"
python pipeline.py "${1:?stage required}"
