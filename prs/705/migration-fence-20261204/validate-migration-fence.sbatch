#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-metadata-fence
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=100G
#SBATCH --time=00:20:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/migration-fence-20261204/job-%j.log
set -euo pipefail
root=$PWD
out="$root/migration-fence-20261204"
dep="$root/deps/ippl"
opal=/flash/project_465002453/opalx-pr705-20261204
test_source="$opal/unit_tests/SpaceCharge/TestFFT2D5Parallel.cpp"
test_exe="$root/build/unit_tests/SpaceCharge/TestFFT2D5Parallel"
filter=FFT2D5ParallelTest.MigrationHalosAndFieldsMatchDirectConvolution
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_TRACKING=0 OPALX_PROFILE_EXTERNAL_FIELDS=0
unset KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY KOKKOS_TOOLS_TUNE_INTERNALS
unset HIP_LAUNCH_BLOCKING AMD_SERIALIZE_KERNEL AMD_SERIALIZE_COPY HIP_API_BLOCKING
test "$(git -C "$dep" rev-parse HEAD)" = 4f6530cced0d1319bd7397a148c707bbff7f778e
git -C "$dep" diff --quiet
test "$(git -C "$opal" rev-parse HEAD)" = 5c9f64624b302da4205a5e47bc02c6c6273cf5a1
git -C "$opal" diff --quiet
cmp "$test_source" "$out/TestFFT2D5Parallel.original.cpp"
restore_test() {
    if cmp -s "$test_source" "$out/TestFFT2D5Parallel.validation.cpp"; then
        cp "$out/TestFFT2D5Parallel.original.cpp" "$test_source"
    else
        echo 'Test source changed unexpectedly; preserving it for inspection.' >&2
        return 1
    fi
}
cp "$out/TestFFT2D5Parallel.validation.cpp" "$test_source"
trap restore_test EXIT
sha256sum "$test_source" > "$out/validation-test-source.sha256"
sha256sum --check binary.sha256
module list > "$out/modules.txt" 2>&1
env | grep -E '^(OMP_|OPENBLAS_|MPICH_GPU_|OPALX_PROFILE_|KOKKOS_TOOLS_|KOKKOS_PROFILE_|HIP_LAUNCH_BLOCKING=|HIP_API_BLOCKING=|AMD_SERIALIZE_)' \
    | sort > "$out/environment.txt"
grep -E 'IPPL_ENABLE_.*PROFILER|OPALX_ENABLE_.*PROFILER|Kokkos_ENABLE_DEBUG:' \
    build/CMakeCache.txt > "$out/profiling-config.txt"
grep -R 'IPPL_ENABLE_TIMER_FENCES' build/_deps/ippl-build --include=flags.make \
    > "$out/timer-build-flags.txt"
mkdir -p "$out/before-np2" "$out/after-np1" "$out/after-np2"
cmake --build build --target TestFFT2D5Parallel --parallel 20 > "$out/before-build.log" 2>&1
sha256sum "$test_exe" > "$out/before-test-binary.sha256"
cd "$out/before-np2"
set +e
timeout 120s srun --ntasks=2 --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
    "$test_exe" --gtest_filter="$filter" > run.log 2>&1
before_status=$?
set -e
echo "$before_status" > exitcode
grep -q 'Timer::enableFences=0' run.log
cd "$root"
git -C "$dep" switch -c codex/pr705-migration-metadata-fence
git -C "$dep" apply --check "$out/ippl-migration-fence.patch"
git -C "$dep" apply "$out/ippl-migration-fence.patch"
git -C "$dep" diff --check
test "$(git -C "$dep" diff --name-only)" = src/Particle/ParticleSpatialLayout.hpp
git -C "$dep" diff -- src/Particle/ParticleSpatialLayout.hpp > "$out/validated.patch"
sha256sum "$dep/src/Particle/ParticleSpatialLayout.hpp" > "$out/dependency-source.sha256"
cmake --build build --target TestFFT2D5Parallel --parallel 20 > "$out/build.log" 2>&1
sha256sum "$test_exe" > "$out/after-test-binary.sha256"
(cd "$out/after-np1" && \
 srun --ntasks=1 --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
     "$test_exe" --gtest_filter="$filter" > run.log 2>&1)
grep -q '\[  PASSED  \] 1 test.' "$out/after-np1/run.log"
grep -q 'Timer::enableFences=0' "$out/after-np1/run.log"
for repeat in 1 2 3; do
    (cd "$out/after-np2" && \
     srun --ntasks=2 --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
         "$test_exe" --gtest_filter="$filter" > "run-$repeat.log" 2>&1)
    grep -q '\[  PASSED  \] 1 test.' "$out/after-np2/run-$repeat.log"
    grep -q 'Timer::enableFences=0' "$out/after-np2/run-$repeat.log"
done
sha256sum --check "$out/dependency-source.sha256"
sha256sum --check "$out/validation-test-source.sha256"
sha256sum --check binary.sha256
git -C "$dep" diff --check
restore_test
trap - EXIT
git -C "$opal" diff --quiet
date -u +%FT%TZ > "$out/VALIDATED"
echo "PASS: baseline exit $before_status; patched solver migration/per-ID check passed on one and two HIP ranks, profiling off."
