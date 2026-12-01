#!/bin/bash -l
#SBATCH --job-name=prab-hierarchy-analysis
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=24G
#SBATCH --time=00:20:00
#SBATCH --output=logs/analysis-%j.log
set -euo pipefail
module load cray-python/3.11.7
export PYTHONPATH="$PWD/analysis:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="/tmp/prab-geometry-mpl-$SLURM_JOB_ID"
export XDG_CACHE_HOME="/tmp/prab-geometry-cache-$SLURM_JOB_ID"
sha256sum --check workflow.sha256
python validate_outputs.py smok "$@"
python analyse_profile.py "$@"

python compare_profiles.py "$@"
