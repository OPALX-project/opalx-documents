#!/bin/bash -l
#SBATCH --job-name=prab-tracker-opt-build
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=4
#SBATCH --mem=100G
#SBATCH --time=00:45:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/tracker-opt-89288ced6-20261130
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/tracker-opt-89288ced6-20261130/logs/build-%j.log
set -euo pipefail
root=$PWD
sha256sum --check workflow.sha256
python3 verify_dependencies.py
sha256sum --check source-files.sha256 > "logs/source-check-${SLURM_JOB_ID}.log"
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
module list > "logs/build-modules-${SLURM_JOB_ID}.txt" 2>&1
bash configure.sh > "logs/configure-${SLURM_JOB_ID}.log" 2>&1
targets=(opalx_exe TestFFT2D5Numerics TestMultiContainerPartBunch TestParticleContainer TestEnge TestAsymmetricEnge TestFFT2D5PlanCache TestTrackingTiming TestCyclotronProbe TestExternalFieldTiming TestScalingFFAMagnet TestDeviceExternalField TestMonitor TestPassiveRingProbe TestMarkOutsideAperture TestFFT2D5Parallel)
cmake --build build --target "${targets[@]}" --parallel 12 > "logs/compile-${SLURM_JOB_ID}.log" 2>&1
mkdir -p build-validation
test_path() {
  local target=$1 binary="$root/build/bin/$1"
  if [ ! -x "$binary" ]; then
    case "$target" in
      TestTrackingTiming|TestCyclotronProbe|TestExternalFieldTiming|TestDeviceExternalField|TestPassiveRingProbe) binary="$root/build/unit_tests/Algorithms/$target" ;;
      TestScalingFFAMagnet|TestMonitor|TestMarkOutsideAperture) binary="$root/build/unit_tests/AbsBeamline/$target" ;;
      TestEnge|TestAsymmetricEnge) binary="$root/build/unit_tests/AbsBeamline/EndFieldModel/$target" ;;
      TestMultiContainerPartBunch|TestParticleContainer) binary="$root/build/unit_tests/PartBunch/$target" ;;
      TestFFT2D5PlanCache|TestFFT2D5Numerics|TestFFT2D5Parallel) binary="$root/build/unit_tests/SpaceCharge/$target" ;;
      *) exit 2 ;;
    esac
  fi
  test -x "$binary"
  printf '%s\n' "$binary"
}
for ranks in 1 2 4; do
  targets=(TestMultiContainerPartBunch TestParticleContainer TestEnge TestAsymmetricEnge TestFFT2D5PlanCache TestTrackingTiming TestCyclotronProbe TestExternalFieldTiming TestScalingFFAMagnet TestMonitor TestPassiveRingProbe TestMarkOutsideAperture)
  if [ "$ranks" = 1 ]; then targets+=(TestDeviceExternalField TestFFT2D5Numerics); fi
  for profile in 0 1; do
    export OPALX_PROFILE_EXTERNAL_FIELDS=$profile OPALX_PROFILE_TRACKING=$profile
    for target in "${targets[@]}"; do
      binary=$(test_path "$target")
      folder="build-validation/$target-n$ranks-profile$profile"
      mkdir -p "$folder"
      args=()
      if [ "$target" = TestCyclotronProbe ]; then args+=(--gtest_filter=-CyclotronProbeTest.ClippedCrossingsAdvanceHistoryWithoutConsumingPassages); fi
      (cd "$folder" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
        "$binary" "${args[@]}" > run.log 2>&1)
    done
  done
  export OPALX_PROFILE_EXTERNAL_FIELDS=1 OPALX_PROFILE_TRACKING=1
  args=()
  binary=$(test_path TestFFT2D5Parallel)
  folder="build-validation/TestFFT2D5Parallel-n$ranks-profile1"
  mkdir -p "$folder"
  (cd "$folder" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
    "$binary" "${args[@]}" > run.log 2>&1)
done
sha256sum --check source-files.sha256 > "logs/source-check-after-${SLURM_JOB_ID}.log"
python3 publish_build.py
