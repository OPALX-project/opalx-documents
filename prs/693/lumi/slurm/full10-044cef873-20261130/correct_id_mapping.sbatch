#!/bin/bash -l
#SBATCH --job-name=prab-full10-idmap
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/full10-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/full10-044cef873-20261130/logs/idmap-%j.log
set -euo pipefail
sha256sum --check correction-workflow.sha256
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="$PWD/postprocess-helpers:$base/naff-dba-deps:$base/naff-python311-deps:$PWD/analysis"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6
export MPLCONFIGDIR="/tmp/prab-full3-analysis-$SLURM_JOB_ID"
export XDG_CACHE_HOME="/tmp/prab-full3-cache-$SLURM_JOB_ID"
export NUMBA_CACHE_DIR="/tmp/prab-full3-numba-$SLURM_JOB_ID"
python correct_id_mapping.py
