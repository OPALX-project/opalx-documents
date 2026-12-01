#!/bin/bash -l
#SBATCH --job-name=prab-gpu-occupancy
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --mem=64G
#SBATCH --time=00:03:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130/logs/occupancy-%j.log
set -euo pipefail
sha256sum --check occupancy-workflow.sha256
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
unset OPALX_TEST_PASSIVE_RING_PROBES KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY
module list > logs/modules-${SLURM_JOB_ID}.txt 2>&1
scontrol show job "$SLURM_JOB_ID" > logs/job-${SLURM_JOB_ID}.txt
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --gres-flags=allow-task-sharing --cpu-bind=cores python3 occupancy_runner.py
