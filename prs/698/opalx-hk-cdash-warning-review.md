# CDash warning review — 2026-11-26

Goal: investigate warnings linked by user at https://my.cdash.org/index.php?project=OPALX . Read-only investigation; no source edits or pushes.

Dashboard response currently selects2026-11-25; explicit26th response says future date relative to its server. Latest completed displayed builds are PR693 revision9c134924d, not COF PR698. All latest completed platform builds show173 passing tests, zero failures. PR698 CSCS jobs were pending when checked.

Representative build IDs:
- CPU Release4638531:50 reported warnings/context entries.48 Enge workspace initialization diagnostics/context entries,2 TPS SliceIterator warning/context.
- ROCm Debug4638548:50 reported entries.46 unused host-policy parameters (repeated host/device compilation contexts),1 unused Kokkos Kernels variable,3 other dependency instantiation context.
- CUDA Debug4638592:44 reported entries.38 host/device constexpr diagnostics for Kokkos Kernels std::complex operations,4 other context/diagnostics,1 signedness test loop,1 unused test helper. One configure warning: IPPL CMakeLists.txt:14 sets CMP0155 OLD (deprecated).

Highest priority: Enge scratch initialization. src/AbsBeamline/EndFieldModel/Enge-inl.icc:48,50 and AsymmetricEnge.h:175,177 declare uninitialized EngeWorkspace. setupWorkspace fills only indices0..n. q_m[0] is [1,-1,0], and getEnge atline84 unconditionally loads gNVec[j-1] before pow(..., exponent). At n=0, the zero-exponent column reads gNVec[1] although onlygNVec[0] was initialized. Mathematical pow(x,0)=1 does not make an uninitialized argument read valid. Not verified by a sanitizer; confirmed statically from table construction and loops. Fix should initialize scratch or avoid accessing zero-power terms, then validate Enge/AsymmetricEnge values and derivatives. Do not merely suppress compiler diagnostic.

Next priority: PR693 src/tps/Algebra/SliceIterator.h:214 signed position increment in iterator-sentinel loops provokes GCC aggressive-loop-optimizations overflow diagnostic. Need inspect bounded caller/termination invariant before prescribing a fix; current observed tests pass.

ROCm TrackReferenceStep.h:196–227 unused parameters are host callback arguments compiled into device variants that abort before calling host std::function. Cleanup can mark/consume device-unused arguments, preserving behavior.
CUDA Kokkos Kernels warnings originate in host LU/complex operations instantiated through host/device-decorated library routines. Do not treat warning's relaxed-constexpr suggestion as a validated fix or alter external dependency code without authorization; consider host-safe complex type/instantiation boundaries or upstream handling.
Two low-priority test warnings: TestFFT2D5Parallel.cpp:152 signed int vs size_t length; TestFFT2D5Numerics.cpp:629 unused expectPotential helper.

Sources: https://my.cdash.org/viewBuildError.php?buildid=4638531&type=1 ; https://my.cdash.org/viewBuildError.php?buildid=4638548&type=1 ; https://my.cdash.org/viewBuildError.php?buildid=4638592&type=1 ; https://my.cdash.org/viewConfigure.php?buildid=4638592 . Warning details fetched with read-only GraphQL POST queries (legacy detail API removed). Local matching PR693 source is /Users/adelmann/git/opalx-tps, clean branch692-..., HEAD9c134924d. It was only read, not changed.
Raw snapshots: /tmp/opalx-cdash-index-20261126.json, /tmp/opalx-cdash-warnings-{4638531,4638548,4638592}.json, /tmp/opalx-cdash-configure-4638592.json . No numerical tests run for this read-only investigation. Next: user-directed warning fixes, prioritizing Enge and then iterator range/termination.
