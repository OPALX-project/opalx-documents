#!/bin/bash -l
#SBATCH --job-name=prab-gpu-ipc-50
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=64G
#SBATCH --time=00:12:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-ipc-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-ipc-044cef873-20261130/logs/experiment-%j.log
set -euo pipefail
sha256sum --check workflow.sha256
module list > logs/modules-${SLURM_JOB_ID}.txt 2>&1
scontrol show job "$SLURM_JOB_ID" > logs/job-${SLURM_JOB_ID}.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 run_experiment.py
