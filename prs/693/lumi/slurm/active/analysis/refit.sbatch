#!/bin/bash -l
#SBATCH --job-name=prab-analysis
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/logs/%j.log
set -euo pipefail
exec bash ./run.sh refit "$@"
