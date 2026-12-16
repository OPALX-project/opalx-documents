At IPPL revision `4f6530cced0d1319bd7397a148c707bbff7f778e`, `ParticleSpatialLayout::update()` queues execution-space device-to-host copies of destination ranks, send counts and send offsets, then reads the host metadata without waiting for those copies to complete.

The earlier two-argument `deep_copy(nDest_h_, nDest_d_)` is synchronous, but it cannot guarantee completion of copies submitted afterward. The explicit-execution-space contiguous copy path in the Kokkos 5.2 HIP build reaches `hipMemcpyAsync` without a post-copy completion fence. Host consumption must not depend on incidental backend serialization or optional timer fences.

Affected code: [ParticleSpatialLayout.hpp](https://github.com/IPPL-framework/ippl/blob/4f6530cced0d1319bd7397a148c707bbff7f778e/src/Particle/ParticleSpatialLayout.hpp#L148-L173).

### Proposed fix

Use one `position_execution_space metadataExec` for all three metadata copies and call `metadataExec.fence("particle migration metadata ready")` before the first host metadata read. Preserve the existing synchronous `nDest` copy and count-exchange policy. No numerical kernels or particle ownership rules change.

Published implementation: [commit 6652e385](https://github.com/IPPL-framework/ippl/commit/6652e385dbf7c493d7875d54cd354a2d6b822275), branch `codex/pr705-migration-metadata-fence`. Only `src/Particle/ParticleSpatialLayout.hpp` changes (6 insertions, 3 deletions). This does not add `setCountExchangeMode` or change to Alltoall.

### Validation

Validated through OPALX's existing `FFT2D5ParallelTest.MigrationHalosAndFieldsMatchDirectConvolution`, which calls the ordinary `solver.solve()` → slab migration → `particles.update()` path. Sources initially on rank zero transfer to the other slab owner, including an initially empty rank. The test checks density/fields against direct convolution, total count, and positions/momenta/fields by particle ID across open/closed paths and both longitudinal deposition modes.

LUMI HIP/gfx90a, Kokkos 5.2: one-rank run and three independent two-rank runs passed with `Timer::enableFences=false`; external profilers and forced serialization were off (job 24252139). The temporary fixture override was restored and is not part of the commit. A subsequent native RF90 benchmark retained all 131072 particles on one and two distinct MI250 GCDs with this header change and timer fences disabled (job 24252754).

The unpatched baseline also passed: **no stale-metadata failure was reproduced**. This fixes the missing completion guarantee, not a demonstrated crash or performance regression. No numerical tolerance was relaxed, and no performance gain is claimed.

Downstream context: [OPALX #705](https://github.com/OPALX-project/OPALX/pull/705) removed a compatibility patch that also carried this completion fence. The fence-only fix should live upstream independently of that patch's count-exchange API changes.
