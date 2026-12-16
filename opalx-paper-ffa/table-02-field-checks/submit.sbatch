#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=32G
#SBATCH --time=00:15:00
#SBATCH --job-name=ffa-table-02-field-check
#SBATCH --chdir=/flash/project_465002453/opalx-paper-ffa/table-02-field-checks
#SBATCH --output=/flash/project_465002453/opalx-paper-ffa/table-02-field-checks/slurm-%A_%a.log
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
test ! -d runs
mkdir runs
for spec in algorithm:1 parallel:1 parallel:2; do
  IFS=: read -r which ranks <<< "$spec"
  d="runs/$which-np$ranks";mkdir "$d"
  if [[ "$which" == algorithm ]]; then exe=TestFFT2D5Algorithm; else exe=TestFFT2D5Parallel; fi
  binding=map_gpu:0
  if [[ "$ranks" == 2 ]]; then binding=map_gpu:0,1; fi
  (cd "$d"
   srun --exact --ntasks="$ranks" --cpus-per-task=7 --gpus-per-task=1 --gpu-bind="$binding" --cpu-bind=cores bash -c 'exec "$1" --gtest_output="xml:tests-rank-${SLURM_PROCID}.xml"' bash "$root/common/bin/$exe" > run.log 2>&1)
done
python analyze.py
