#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=prab-enge-workspace-50
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:08:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-workspace-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-workspace-044cef873-20261130/logs/profile-%j.log
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
unset OPALX_TEST_PASSIVE_RING_PROBES KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY
sha256sum --check workflow.sha256 > logs/profile-workflow-${SLURM_JOB_ID}.log
scontrol show job "$SLURM_JOB_ID" > logs/job-${SLURM_JOB_ID}.txt
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --gres-flags=allow-task-sharing --cpu-bind=cores python3 profile_runner.py
