#!/bin/bash -l
set -euo pipefail
root=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/external-timers-89288ced6-20261130
deps=/flash/project_465002453/opalx/build
previous=/flash/project_465002453/opalx-pr693
lib="$previous/lapack-gfortran/lib"
flags="-Wl,--whole-archive $lib/liblapacke.a -Wl,--no-whole-archive $lib/liblapack.a $lib/libblas.a -L/opt/cray/pe/mpich/8.1.32/ofi/amd/6.0/lib -L/opt/cray/pe/mpich/8.1.32/gtl/lib -L/opt/cray/pe/libsci/25.03.0/AMD/6.0/x86_64/lib /usr/lib64/libgfortran.so.4 -lquadmath -lm"
cmake -S "$root/src" -B "$root/build" \
 -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_STANDARD=20 \
 -DCMAKE_CXX_COMPILER=amdclang++ -DCMAKE_C_COMPILER=cc \
 -DBUILD_SHARED_LIBS=OFF -DOPALX_ENABLE_UNIT_TESTS=ON \
 -DOPALX_EMBED_BUILD_METADATA=OFF -DIPPL_EMBED_BUILD_METADATA=OFF \
 -DOPALX_PLATFORMS=HIP -DIPPL_PLATFORMS=HIP -DPLATFORMS=HIP \
 -DIPPL_GIT_TAG=78651d0ba01a831333bf515cf37c2349a2511135 \
 -DARCH=GFX90A -DCMAKE_HIP_ARCHITECTURES=gfx90a -DCMAKE_HIP_FLAGS=--offload-arch=gfx90a \
 -DKokkos_ARCH_ZEN3=ON -DKokkos_ARCH_AMD_GFX90A=ON -DKokkos_ENABLE_HIP=ON \
 -DKokkos_ENABLE_DEBUG=OFF -DKokkos_ENABLE_DEBUG_BOUNDS_CHECK=OFF \
 -DHeffte_ENABLE_ROCM=ON -DHeffte_ENABLE_GPU_AWARE_MPI=OFF \
 -DOPALX_USE_INSTALLED_HDF5=OFF -DOPALX_USE_INSTALLED_H5HUT=OFF \
 -DFETCHCONTENT_SOURCE_DIR_IPPL="$root/deps/ippl" \
 -DFETCHCONTENT_SOURCE_DIR_HDF5="$deps/_deps/hdf5-src" \
 -DFETCHCONTENT_SOURCE_DIR_H5HUT="$deps/_deps/h5hut-src" \
 -DFETCHCONTENT_SOURCE_DIR_GTEST="$deps/_deps/gtest-src" \
 -DFETCHCONTENT_SOURCE_DIR_KOKKOS="$deps/_deps/ippl-build/_deps/kokkos-src" \
 -DFETCHCONTENT_SOURCE_DIR_HEFFTE="$deps/_deps/ippl-build/_deps/heffte-src" \
 -DFETCHCONTENT_SOURCE_DIR_KOKKOSKERNELS="$root/deps/kokkoskernels" \
 -DFETCHCONTENT_SOURCE_DIR_OPALX_LAPACK="$deps/_deps/opalx_lapack-src" \
 -DCMAKE_EXE_LINKER_FLAGS:STRING="$flags"
