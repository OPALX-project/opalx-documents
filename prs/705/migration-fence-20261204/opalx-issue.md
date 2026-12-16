Upstream tracker: [IPPL-framework/ippl#631](https://github.com/IPPL-framework/ippl/issues/631).

[OPALX #705](https://github.com/OPALX-project/OPALX/pull/705) removed #700's IPPL compatibility patch, which carried both count-exchange API changes and a particle-migration metadata completion fence. The IPPL revision actually used in the LUMI build, `4f6530cced0d1319bd7397a148c707bbff7f778e`, still lacks the latter guarantee.

`ParticleSpatialLayout::update()` submits execution-space copies of destination ranks, send counts and send offsets, then reads host metadata without a completion fence for those copies. The earlier synchronous destination-count copy does not cover later transfers. This should be correct with profiling/timer fences disabled and should not rely on incidental backend serialization.

A minimal upstream implementation is published as [IPPL commit 6652e385](https://github.com/IPPL-framework/ippl/commit/6652e385dbf7c493d7875d54cd354a2d6b822275) on `codex/pr705-migration-metadata-fence`: use one execution-space instance for the three copies and fence it before host reads. The synchronous `nDest` copy and existing count-exchange policy remain unchanged. No `setCountExchangeMode` API or FFT2D5 Alltoall selection is restored.

### Requested integration

- [ ] Review/integrate the upstream fix and ensure the IPPL revision actually used by OPALX contains it. If a temporary dependency patch is needed, carry only this fence change.
- [ ] Keep the count-exchange policy unchanged when restoring the completion guarantee.
- [ ] Retain a profiling-off, multi-rank check through the ordinary FFT2D5 migration path, with real transfers and per-ID state/field checks.

The IPPL feature branch is published but not merged. OPALX #705 is currently at `5c9f64624b302da4205a5e47bc02c6c6273cf5a1`; publishing the IPPL branch alone does not make existing OPALX dependency caches use the fix.

### Validation and limits

LUMI HIP/gfx90a with Kokkos 5.2: the existing `FFT2D5ParallelTest.MigrationHalosAndFieldsMatchDirectConvolution` passed on one MPI rank and in three independent two-rank launches, with `Timer::enableFences=false`. It exercises `solver.solve()` → slab migration → `particles.update()`, including sources transferred from rank zero to an initially empty owner, and checks count, per-ID positions/momenta/fields, and density/fields against direct convolution. The unpatched baseline also passed: **a stale-metadata failure was not reproduced**. This is a completion-contract fix, not a demonstrated crash fix. No solver tolerance changed.

A separate native check used one frozen fence-patched executable for a 90 pi mm mrad RF / `PIPEMODE=NONE` case: 131072 particles, 128 x 128 x 763 mesh, batch size 128, 20 ps steps, 11000-step segments covering the seam, both slab interiors and the half-ring boundary. All particles were retained with finite phase space on one and two distinct MI250 GCDs. Temporary benchmark instrumentation was restored and is not part of the published source change.

Current OPALX rejects IPPL's `--timer-fences off` CLI argument. The native experiment therefore used a temporary environment-controlled timer override; the unit-test fixture also set the existing timer flag directly. The profiling-off validation must explicitly account for this rather than assuming a CLI argument reaches the fixture or launcher.

### Separate scaling observation

For the matched short native segment, one active GCD took **130.6 s** and two took **188.3 s**, with sampling disabled for elapsed measurements. Per-solve diagnostics showed changing fixed-slab load imbalance and migration/halo overhead; the exact transport, packing/planning and waiting costs were not isolated. This was one elapsed pair with GPU IPC disabled. **The correctness fence is not a demonstrated remedy for the 44% longer two-GPU runtime.** These performance findings should not be used to justify removing the synchronization fix or changing the count-exchange policy as part of this integration.
