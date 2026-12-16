#!/bin/bash -l
set -euo pipefail
root=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
source=/flash/project_465002453/opalx-pr705-20261204
cache=/flash/project_465002453/opalx/build
lib=/flash/project_465002453/opalx-pr693/lapack-gfortran/lib
flags="-Wl,--whole-archive $lib/liblapacke.a -Wl,--no-whole-archive $lib/liblapack.a $lib/libblas.a -L/opt/cray/pe/mpich/8.1.32/ofi/amd/6.0/lib -L/opt/cray/pe/mpich/8.1.32/gtl/lib -L/opt/cray/pe/libsci/25.03.0/AMD/6.0/x86_64/lib /usr/lib64/libgfortran.so.4 -lquadmath -lm"
test "$(git -C "$source" rev-parse HEAD)" = 10a229c3ddd417f3ca915b74e1ff154848567a8d
test -z "$(git -C "$source" status --porcelain --untracked-files=no)"
test "$(git -C "$root/deps/ippl" rev-parse HEAD)" = 4f6530cced0d1319bd7397a148c707bbff7f778e
cmake -S "$source" -B "$root/build" \
 -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_STANDARD=20 \
 -DCMAKE_CXX_COMPILER=amdclang++ -DCMAKE_C_COMPILER=cc \
 -DBUILD_SHARED_LIBS=OFF -DOPALX_ENABLE_UNIT_TESTS=ON \
 -DOPALX_EMBED_BUILD_METADATA=OFF -DIPPL_EMBED_BUILD_METADATA=OFF \
 -DOPALX_PLATFORMS=HIP -DIPPL_PLATFORMS=HIP -DPLATFORMS=HIP \
 -DIPPL_GIT_TAG=4f6530cced0d1319bd7397a148c707bbff7f778e \
 -DARCH=GFX90A -DCMAKE_HIP_ARCHITECTURES=gfx90a -DCMAKE_HIP_FLAGS=--offload-arch=gfx90a \
 -DKokkos_ARCH_ZEN3=ON -DKokkos_ARCH_AMD_GFX90A=ON -DKokkos_ENABLE_HIP=ON \
 -DKokkos_ENABLE_DEBUG=OFF -DKokkos_ENABLE_DEBUG_BOUNDS_CHECK=OFF \
 -DHeffte_ENABLE_ROCM=ON -DHeffte_ENABLE_GPU_AWARE_MPI=OFF \
 -DOPALX_USE_INSTALLED_HDF5=OFF -DOPALX_USE_INSTALLED_H5HUT=OFF \
 -DFETCHCONTENT_SOURCE_DIR_IPPL="$root/deps/ippl" \
 -DFETCHCONTENT_SOURCE_DIR_HDF5="$cache/_deps/hdf5-src" \
 -DFETCHCONTENT_SOURCE_DIR_H5HUT="$cache/_deps/h5hut-src" \
 -DFETCHCONTENT_SOURCE_DIR_GTEST="$cache/_deps/gtest-src" \
 -DFETCHCONTENT_SOURCE_DIR_KOKKOS="$cache/_deps/ippl-build/_deps/kokkos-src" \
 -DFETCHCONTENT_SOURCE_DIR_HEFFTE="$cache/_deps/ippl-build/_deps/heffte-src" \
 -DFETCHCONTENT_SOURCE_DIR_KOKKOSKERNELS=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/candidate-buffer-reuse-20261201/deps/kokkoskernels \
 -DFETCHCONTENT_SOURCE_DIR_OPALX_LAPACK="$cache/_deps/opalx_lapack-src" \
 -DCMAKE_EXE_LINKER_FLAGS:STRING="$flags"
