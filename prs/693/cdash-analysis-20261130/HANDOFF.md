# CDash analysis complete — 2026-11-30

Goal: diagnose dashboard failures before making changes. No source edits or
external posts/commits/pushes. Source remains clean at27a4f6d1a in opalx-match.

Current revision is confirmed by build-directory/compiler/test commands and
GitHub status, not build names alone. Correct MATCH branch/PR699.

Final findings:
- CUDA Release/Debug4659024/4659025: TestKv.cpp113/142 Kokkos extended lambdas
  inside private GTest TestBody; move reductions to namespace helpers.
- HIP Release/Debug4659001/4659000: MatchCmd.cpp252/329 zero-argument optional
  emplace rejected by is_constructible; matches known LLVM59865 nested initializer
  pattern. Explicit-value/constructor candidate requires exact HIP CI verification.
- Latest OpenMP Debug4659037: four expensive DBA/MATCH targets time out at300s;
  plus TestTPSIntegrationMPI times out BEFORE launch because Slurm nodes busy.
  No captured numerical assertion failures. OpenMP Release1/4-rank jobs195/195pass.
- Existing warnings: fclose-deleter template attributes, unbraced GTest macro if;
  HIP warning records are optional-overload notes/failed-build wrapper. IPPL
  CMP0155 deprecation is separate dependency housekeeping.
- PR300 has unrelated beam-beam/HDF5 CUDA runtime failures on8e98d11e.

ANALYSIS.md is the detailed report; summary.json and raw compiler/test/dashboard
records are saved here. Primary NVIDIA/LLVM references are linked in report.
Standalone optional mini-cases pass current Clang21/libc++ and GCC13.5; the
exact ROCm frontend is unavailable. Mixed preprocessed experiment was invalid
from compiler builtin incompatibility, not evidence of reproducing the HIP bug.

Proposed next action: portability fixes first; bound Debug fixture work using
existing test registration/launch conventions and unchanged300s/time tolerances,
then warning cleanup and full CPU/MPI plus GPU/Debug CI. Need separate handling
of Slurm allocation contention. Overlapping elements remain deferred.
No process from this analysis remains running. Await user instruction for fixes.
