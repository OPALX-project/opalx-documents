#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=prab-enge-workspace-build
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=4
#SBATCH --mem=100G
#SBATCH --time=00:30:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-workspace-044cef873-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/enge-workspace-044cef873-20261130/logs/build-%j.log
set -euo pipefail
sha256sum --check workflow.sha256 > logs/workflow-check-${SLURM_JOB_ID}.log
sha256sum --check source-files.sha256 > logs/source-check-${SLURM_JOB_ID}.log
python3 verify_dependencies.py
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_PROFILE_TRACKING=0
module list > logs/modules-${SLURM_JOB_ID}.txt 2>&1
bash configure.sh > logs/configure-${SLURM_JOB_ID}.log 2>&1
cmake --build build --target opalx_exe TestEnge TestAsymmetricEnge TestScalingFFAMagnet TestDeviceExternalField TestFFT2D5Parallel --parallel 12 > logs/compile-${SLURM_JOB_ID}.log 2>&1
root=$PWD
for ranks in 1 2 4; do
 targets=(TestEnge TestAsymmetricEnge TestScalingFFAMagnet TestFFT2D5Parallel)
 if [ "$ranks" = 1 ]; then targets+=(TestDeviceExternalField); fi
 for target in "${targets[@]}"; do
  case "$target" in
   TestEnge|TestAsymmetricEnge) binary="$root/build/unit_tests/AbsBeamline/EndFieldModel/$target" ;;
   TestScalingFFAMagnet) binary="$root/build/unit_tests/AbsBeamline/$target" ;;
   TestDeviceExternalField) binary="$root/build/unit_tests/Algorithms/$target" ;;
   TestFFT2D5Parallel) binary="$root/build/unit_tests/SpaceCharge/$target" ;;
  esac
  if [ -x "$root/build/bin/$target" ]; then binary="$root/build/bin/$target"; fi
  folder="$root/build-validation/$target-n$ranks";mkdir -p "$folder"
  (cd "$folder" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores "$binary" > run.log 2>&1)
 done
done
sha256sum --check source-files.sha256 > logs/source-check-after-${SLURM_JOB_ID}.log
python3 publish_build.py
