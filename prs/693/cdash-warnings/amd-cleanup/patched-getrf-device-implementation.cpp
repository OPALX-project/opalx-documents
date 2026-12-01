#include <Kokkos_Core.hpp>
#include "/Users/adelmann/git/opalx-tps/build_openmp/_deps/kokkoskernels-opalx-src/batched/dense/impl/KokkosBatched_Getrf_Serial_Internal.hpp"
#include <KokkosBatched_Getrf.hpp>
int factor(double* matrix, int* pivots) {
  Kokkos::View<double**, Kokkos::LayoutRight, Kokkos::HostSpace, Kokkos::MemoryTraits<Kokkos::Unmanaged>> a(matrix, 4, 4);
  Kokkos::View<int*, Kokkos::HostSpace, Kokkos::MemoryTraits<Kokkos::Unmanaged>> p(pivots, 4);
  return KokkosBatched::Impl::SerialGetrfInternalDevice<KokkosBatched::Algo::Getrf::Unblocked>::invoke(a, p);
}
