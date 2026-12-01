#!/bin/bash -l
#SBATCH --job-name=pr693-rf-gate
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=24G
#SBATCH --time=02:00:00
set -euo pipefail
base=/flash/project_465002453/2d5-PRAB-PAPER
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$base/analysis:$base/analysis/python-deps${PYTHONPATH:+:$PYTHONPATH}"
export MPLCONFIGDIR="/tmp/prab-rf-smoke-mpl-${SLURM_JOB_ID}"
srun --ntasks=1 --cpu-bind=cores "$HOME/.venv-h6/bin/python" \
    "$base/analysis/validate_rf_smokes.py" --base "$base" --submit-production
