#!/bin/bash -l
#SBATCH --job-name=pr693-window-fits
#SBATCH --account=project_465002453
#SBATCH --partition=dev-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=24G
#SBATCH --time=00:30:00
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/pr693-20261124/windows-%j.log
set -euo pipefail
root=/flash/project_465002453/2d5-PRAB-PAPER/pr693-20261124
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$root/benchmark:$root/benchmark/python-deps"
~/.venv-h6/bin/python "$root/analyze_turn_windows.py" "$root/benchmark" "$root/turn-window-analysis"
