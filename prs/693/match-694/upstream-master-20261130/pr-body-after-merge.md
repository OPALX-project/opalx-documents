## KV MATCH review summary

This PR provides an end-to-end **COF → self-consistent transverse KV MATCH → KV distribution → native one-turn tracking** workflow. COF supplies the external-field reference orbit; MATCH determines the periodic covariance at prescribed current and emittances. The latest integration is [5b386eb0ad](https://github.com/OPALX-project/OPALX/commit/5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0), merging upstream master [89288ced69](https://github.com/OPALX-project/OPALX/commit/89288ced694b96d0f50e71c69469f49ae57264e3). See [#694](https://github.com/OPALX-project/OPALX/issues/694) for derivations, implementation history and detailed results; this PR implements part of that issue.

CI portability and Debug follow-up: [3d5503e58d](https://github.com/OPALX-project/OPALX/commit/3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb) ([changes and results](https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7269010248)).

Master's COF input protection and atomic output permissions/group handling take precedence; MATCH retains its lattice/species snapshot. Added regressions cover completed CALL inputs, path/symlink/hard-link aliases and output metadata.

### Implementation

- **MATCH:** retain an independent COF lattice/species snapshot and construct actual external half-maps. NS controls Strang subdivision per retained body/drift interval. The outer iteration recomputes midpoint density and KV kicks, preserves prescribed emittances and checks a fresh final periodic pass. Only converged results are published; failures invalidate previous results. Zero-current matching remains available.
- **Distribution:** `TYPE=KV, MOMENTS=matched` samples the true 4D KV shell, giving a uniform transverse spatial ellipse. Section-to-common-time conversion retains reference momentum and arrival correlations. Longitudinal RMS widths remain prescribed initial parameters; input correlations are overwritten. Finite samples fluctuate statistically, without whitening; MPI ranks use independent streams.
- **Tracking:** `FIELDSOLVER, TYPE=KV` uses live global RMS moments through the existing space-charge configuration/factory. Current is explicit and must agree with MATCH; it is independent of `BCHARGE` and longitudinal sample length. The existing synchronized boundary controller is reused for stateless KV.

After a successful COF named `ORBIT`:

```text
MATCHED: MATCH, ORBIT=ORBIT, SPACECHARGE=KV, CURRENT=1000,
    EMITTANCES_N={2e-6,7e-6}, NS=16, OUTPUT="matched.json";
DIST: DISTRIBUTION, TYPE=KV, NPARTDIST=256, MOMENTS=MATCHED,
    SIGMAZ=1e-9, SIGMAPZ=4.9023677663749815e-6;
FS: FIELDSOLVER, TYPE=KV, CURRENT=1000;
```

`EMITTANCES_N` means normalized RMS **x/y plane** emittances [m], without pi. Reported particle eigenphases are folded; they do not determine full tune winding.

### Scope and review priorities

Exactly one fresh bunch/beam/source in a static magnetic RING, with supported uncoupled transverse transport. This is a **transverse coasting approximation**: tracking supplies force-equivalent transverse E with B=0 and no longitudinal force. These are not physical self-field diagnostics; spin is rejected. Gaussian matching, longitudinal/finite-bunch 6D equilibrium and **overlapping elements remain deferred**.

Please focus review on current/perveance normalization, coordinate/reference conversion, covariance self-consistency, snapshot ownership and MPI failure paths. Also inspect the narrow hard-edge seam rule: only unresolved aligned joins are accepted; resolved overlaps remain rejected. Ideal `HGAP=0` SBENDs now permit an independent chamber `APERTURE`.

### Validation

- **199/199 CTest targets passed in both Release and Debug at the master merge**, including **20 two-rank targets in each** (129.26 s / 320.71 s); seven existing conditional GTest skips, no CTest targets or new regression cases skipped. Focused COF/MATCH: **6/6**. Both incremental builds, Doxygen, formatting and whitespace checks are clean.
- Actual DBA OPALX input runs, outside unit tests: **0/100/1000 A × one/two ranks**, all **256 particles retained** for one turn. COF/MATCH JSON agrees exactly across rank counts. Maximum emittance change relative to the drawn initial sample: **0.06076%**; population-covariance errors retain finite-sample noise.
- NS=2/4/8/16/32 confirms second-order phase convergence against the independent KV reference. Native DT halving changes the scaled final covariance by **9.26e-5**. Separate four-seed sampler fixtures show approximately **N^-1/2** convergence.
- Debug fixtures reuse immutable plans and use a similar, smaller native ring. The isolated DBA target improves **95.95 → 62.67 s**; tolerances, timeouts and launch patterns are unchanged.

**CUDA/HIP/SYCL verification remains pending CI.** Large-population native tracking remains follow-up work. The input-only DBA examples are in `~/git/rings/match-test/dba-kv`, outside this source PR.
