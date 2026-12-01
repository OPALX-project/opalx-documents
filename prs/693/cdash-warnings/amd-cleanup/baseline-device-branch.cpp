#include <mpi.h>
#include <Kokkos_Atomic.hpp>
#include <Kokkos_NumericTraits.hpp>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <functional>
#include <stdexcept>
#include "OPALTypes.h"
#include "Steppers/BorisPusher.h"
#undef KOKKOS_IF_ON_HOST
#define KOKKOS_IF_ON_HOST(CODE) {}
#undef KOKKOS_IF_ON_DEVICE
#define KOKKOS_IF_ON_DEVICE(CODE) { KOKKOS_IMPL_STRIP_PARENS(CODE) }
#include "/Users/adelmann/git/opalx-documents/prs/693/cdash-warnings/amd-cleanup/baseline-TrackReferenceStep.h"
