#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-refpath-fix
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=32G
#SBATCH --time=00:15:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/logs/hip-reference-fix-%j.log
set -euo pipefail
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
root=$PWD
source=/flash/project_465002453/opalx-pr705-20261204
test_exe="$root/build/unit_tests/SpaceCharge/TestReferencePath"
out="$root/hip-reference-fix"
mkdir -p "$out/before" "$out/np1" "$out/np2"
test "$(git -C "$source" rev-parse HEAD)" = 10a229c3ddd417f3ca915b74e1ff154848567a8d
git -C "$source" diff --check
git -C "$source" diff --exit-code -- src
git -C "$source" diff -- unit_tests/SpaceCharge/TestReferencePath.cpp > "$out/test.patch"
sha256sum "$source/unit_tests/SpaceCharge/TestReferencePath.cpp" > "$out/test-source.sha256"
sha256sum "$test_exe" > "$out/before-binary.sha256"
cd "$out/before"
if srun --ntasks=1 --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
    "$test_exe" --gtest_filter=ReferencePathTest.LargePathsHaveOrderedPrefixesAndExactBoxes \
    > run.log 2>&1; then
    echo 'Unexpected success: original failure was not reproduced.'
    exit 1
else
    before_status=$?
    echo "$before_status" > exitcode
fi
grep -q 'TestReferencePath.cpp:272' run.log
grep -q '2.29794633827385' run.log
cd "$root"
cmake --build build --target TestReferencePath --parallel 20 > "$out/build.log" 2>&1
sha256sum "$test_exe" > "$out/after-binary.sha256"
for ranks in 1 2; do
    (cd "$out/np$ranks" && \
     srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores \
       "$test_exe" > run.log 2>&1)
    grep -q '\[  PASSED  \] 4 tests.' "$out/np$ranks/run.log"
done
sha256sum --check "$out/test-source.sha256"
sha256sum --check binary.sha256
git -C "$source" diff --check
date -u +%FT%TZ > "$out/VALIDATED"
echo 'PASS: original HIP failure reproduced; full reference-path suite passed on one and two ranks.'
