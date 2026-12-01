#!/bin/bash -l
#SBATCH --job-name=pr693-production-analysis
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --gpus-per-node=1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --mem=24G
#SBATCH --time=02:00:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/results/production-analysis-%j.log
set -euo pipefail
export PYTHONPATH="$PWD:$PWD/python-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
~/.venv-h6/bin/python analyze_production_f8.py
