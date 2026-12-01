# KV MATCH command, sampler and native tracking

Goal: connect the already-tested transverse coasting KV outer iteration to COF/MATCH,
generate a real KV particle distribution from its moments, and validate one-turn DBA
tracking with consistent live-RMS analytic coasting self-fields. Do not commit or push
before presenting results. Overlaps stay deferred and existing acceptance is unchanged.

Base: /Users/adelmann/git/opalx-match, branch 694-add-named-match-command-part1,
69763c5b735bcf6e3375624e7b9aa32a489f0cb9, initially clean.

Design under implementation:
- Preserve the existing zero-current command and Gaussian sampling path.
- Add explicitly selected KV/coasting current and NS controls; normalized plane
  emittances are x/y for KV, existing phase-order convention for zero-current modes.
- Retain an independent prepared COF runtime lattice/reference for later half-map
  construction, instead of using later edited live definitions. Failed reruns invalidate it.
- Align both end frames to the COF periodic section; reject resolved tilt/coupling.
- Native KV sampler draws a uniform S3 shell, radius 2 in whitened transverse
  coordinates, with separately prescribed longitudinal widths. No longitudinal match.
- Add analytic coasting KV as an existing SpaceChargeAlgorithm implementation, with
  explicit current, live global RMS density and electric/magnetic fields; no PIC charge
  normalization from arbitrary bunch length. Single beam/source, no emission/overlaps.
- Parser and numerical regression fixtures remain C++; input runs go outside unit_tests.

Validation planned: focused regressions, full unit suite including MPI, Doxygen/format,
DBA COF/MATCH/input tracking zero and nonzero current, DT/NS and sampling checks,
one/two ranks. Any model/coordinate limitation or failure must be reported honestly.

Status: source inspection complete, implementation starting. No edits yet.
