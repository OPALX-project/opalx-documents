#!/bin/bash -l
#SBATCH --job-name=prab-naff100
#SBATCH --account=project_465002453
#SBATCH --partition=small
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --mem=64G
#SBATCH --time=01:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/analysis/naff100-20261201
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/analysis/naff100-20261201/logs/naff100-%j.log
set -euo pipefail
sha256sum --check workflow.sha256
module load cray-python/3.11.7
base=/flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/postprocess-helpers:$base/naff-dba-deps:$base/naff-python311-deps:/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/analysis"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/analysis/naff100-20261201ERS=6
export MPLCONFIGDIR="/tmp/prab-naff100-$SLURM_JOB_ID" XDG_CACHE_HOME="/tmp/prab-naff100-cache-$SLURM_JOB_ID" NUMBA_CACHE_DIR="/tmp/prab-naff100-numba-$SLURM_JOB_ID"
python analyse_100turn.py
