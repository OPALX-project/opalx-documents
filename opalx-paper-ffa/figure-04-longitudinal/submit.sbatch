#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --gpus-per-node=1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --mem=32G
#SBATCH --time=00:10:00
#SBATCH --job-name=ffa-figure-04-longitudin
#SBATCH --chdir=/flash/project_465002453/opalx-paper-ffa/figure-04-longitudinal
#SBATCH --output=/flash/project_465002453/opalx-paper-ffa/figure-04-longitudinal/slurm-%A_%a.log
set -euo pipefail
root=/flash/project_465002453/opalx-paper-ffa
module load cray-python/3.11.7
export PYTHONPATH="$root/common/python:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-dba-deps:/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_PROC_BIND=false
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_TRACKING=0 OPALX_PROFILE_EXTERNAL_FIELDS=0
export MPLCONFIGDIR="/tmp/ffa-paper-mpl-$SLURM_JOB_ID" NUMBA_CACHE_DIR="/tmp/ffa-paper-numba-$SLURM_JOB_ID"
unset OPALX_TEST_PASSIVE_RING_PROBES OPALX_FFA_SCALING_CHECK OPALX_FFA_SAMPLE_EVERY
unset KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY HIP_LAUNCH_BLOCKING AMD_SERIALIZE_KERNEL AMD_SERIALIZE_COPY
sha256sum --check "$root/common/binaries.sha256"
sha256sum --check "$root/common/inputs.sha256"
sha256sum analyze.py submit.sbatch > "scripts-$SLURM_JOB_ID.sha256"
module list > "modules-$SLURM_JOB_ID.txt" 2>&1
scontrol show job "$SLURM_JOB_ID" > "job-$SLURM_JOB_ID.txt"
python analyze.py
