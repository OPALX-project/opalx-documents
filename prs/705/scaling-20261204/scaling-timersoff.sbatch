#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-scaling-1v2
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=100G
#SBATCH --time=00:35:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/scaling-20261204-native-timersoff
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/scaling-20261204-native-timersoff/job-%j.log
set -euo pipefail
out=$PWD
root=$(dirname "$out")
opal=/flash/project_465002453/opalx-pr705-20261204
source_file="$opal/src/SpaceCharge/FFT2D5/FFT2D5Algorithm.cpp"
main_source="$opal/src/Main.cpp"
test ! -f "$out/bin/opalx"
test "$(git -C "$opal" rev-parse HEAD)" = 5c9f64624b302da4205a5e47bc02c6c6273cf5a1
git -C "$opal" diff --quiet
cmp "$source_file" "$out/FFT2D5Algorithm.original.cpp"
cmp "$main_source" "$out/Main.original.cpp"
test "$(sha256sum "$root/deps/ippl/src/Particle/ParticleSpatialLayout.hpp" | cut -d ' ' -f1)" = 59f4103b4f3f2098222d23edb16f0b11124094813714988cb9c7a718d3d7516f
restore_source() {
    if cmp -s "$source_file" "$out/FFT2D5Algorithm.instrumented.cpp"; then
        cp "$out/FFT2D5Algorithm.original.cpp" "$source_file"
        if cmp -s "$main_source" "$out/Main.instrumented.cpp"; then
            cp "$out/Main.original.cpp" "$main_source"
        else
            echo 'Main source changed unexpectedly; preserving it.' >&2
            return 1
        fi
    else
        echo 'Source changed unexpectedly; preserving it for inspection.' >&2
        return 1
    fi
}
cp "$out/FFT2D5Algorithm.instrumented.cpp" "$source_file"
cp "$out/Main.instrumented.cpp" "$main_source"
trap restore_source EXIT
git -C "$opal" diff -- src/SpaceCharge/FFT2D5/FFT2D5Algorithm.cpp src/Main.cpp > diagnostic-instrumentation.patch
git -C "$opal" diff --check
sha256sum "$source_file" "$main_source" "$root/deps/ippl/src/Particle/ParticleSpatialLayout.hpp" > source.sha256
cmake -S "$opal" -B "$root/build" > configure.log 2>&1
cmake --build "$root/build" --target opalx_exe --parallel 20 > build.log 2>&1
mkdir -p bin
cp "$root/build/src/opalx" bin/opalx
sha256sum "$out/bin/opalx" > binary.sha256
restore_source
trap - EXIT
git -C "$opal" diff --quiet
(cd "$root/input-snapshot" && sha256sum --check SHA256SUMS)
(cd "$root" && sha256sum --check binary.sha256)
python3 prepare_scaling.py
module list > modules.txt 2>&1
scontrol show job "$SLURM_JOB_ID" > slurm-job.txt
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
export OPALX_PROFILE_TRACKING=0 OPALX_PROFILE_EXTERNAL_FIELDS=0 OPALX_FFA_SCALING_CHECK=1
unset KOKKOS_TOOLS_LIBS KOKKOS_PROFILE_LIBRARY KOKKOS_TOOLS_TUNE_INTERNALS
unset HIP_LAUNCH_BLOCKING AMD_SERIALIZE_KERNEL AMD_SERIALIZE_COPY HIP_API_BLOCKING
unset OPALX_TEST_PASSIVE_RING_PROBES
env | grep -E '^(OMP_|OPENBLAS_|MPICH_GPU_|OPALX_PROFILE_|OPALX_FFA_|KOKKOS_TOOLS_|KOKKOS_PROFILE_)' | sort > environment.txt
for spec in smoke-np2:2:0 elapsed-np1:1:0 elapsed-np2:2:0 diagnostic-np2:2:100 diagnostic-np1:1:100; do
    IFS=: read -r name ranks every <<< "$spec"
    export OPALX_FFA_SAMPLE_EVERY="$every"
    binding=map_gpu:0
    if [ "$ranks" = 2 ]; then binding=map_gpu:0,1; fi
    sha256sum --check binary.sha256
    (cd "$name"
     date -u +%FT%TZ > STARTED
     /usr/bin/time -p -o wall-time.txt \
       srun --exact --ntasks="$ranks" --cpus-per-task=7 --gpus-per-task=1 \
         --gpu-bind="$binding" --cpu-bind=cores --distribution=block:block \
         "$out/bin/opalx" --info 1 --2D5BatchSize 128 benchmark.in \
         > run.log 2> run.stderr
     date -u +%FT%TZ > COMPLETED)
    echo "COMPLETED $name"
done
sha256sum --check binary.sha256
(cd "$root" && sha256sum --check binary.sha256)
date -u +%FT%TZ > RUNS_COMPLETED
