#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=1
#SBATCH --array=50,70,90
#SBATCH --mem=64G
#SBATCH --time=02:30:00
#SBATCH --job-name=ffa-figure-02-tune-footp
#SBATCH --chdir=/flash/project_465002453/opalx-paper-ffa/figure-02-tune-footprints
#SBATCH --output=/flash/project_465002453/opalx-paper-ffa/figure-02-tune-footprints/slurm-%A_%a.log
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
if [[ "${MODE:-production}" == combine ]]; then
  python analyze.py --combine
  exit
fi
if [[ "${MODE:-production}" == smoke ]]; then
  python analyze.py --gate
  (cd gate/smoke
   date -u +%FT%TZ > STARTED
   srun --ntasks=1 --cpus-per-task=7 --gpus-per-task=1 --gpu-bind=map_gpu:0 --cpu-bind=cores "$root/common/bin/opalx" --info 1 --2D5BatchSize 128 benchmark.in > run.log 2>run.stderr
   date -u +%FT%TZ > COMPLETED)
  python analyze.py --check-gate
  exit
fi
test -f gate/VALIDATED.json
e="$SLURM_ARRAY_TASK_ID"
python analyze.py --prepare --emittance "$e"
for mode in on off; do
  run="runs/e$e-rf-$mode"
  (cd "$run"
   date -u +%FT%TZ > STARTED
   /usr/bin/time -p -o wall-time.txt srun --ntasks=1 --cpus-per-task=7 --gpus-per-task=1 --gpu-bind=map_gpu:0 --cpu-bind=cores "$root/common/bin/opalx" --info 1 --2D5BatchSize 128 benchmark.in > run.log 2>run.stderr
   date -u +%FT%TZ > COMPLETED)
done
python analyze.py --emittance "$e"
