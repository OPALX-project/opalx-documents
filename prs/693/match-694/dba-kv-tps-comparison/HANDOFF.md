# DBA KV / TPS comparison — committed, pushed and issue updated

## Completed request

User authorized committing/pushing the covariance correction and DBA KV
regressions, then updating #694. All requested publication work is complete.
No pending processes, approval requests or repository changes remain.

## Publication

Checkout: /Users/adelmann/git/opalx-match
Branch: 694-add-named-match-command-part1
Commit: cf5344e8b3d35edc4a90a04293c13d9cedf5c231
Parent: e7d1fe5d452c5335e8b514a463ac9b6beb00acc8
Title: Stabilize covariance transport and validate DBA KV space charge

Normal push succeeded. git ls-remote and PR #699 head both match this commit.
Working tree is clean. All five committed blobs exactly match the SHA-256
snapshot from the successful full test run. No source changes were made during
publication and no repeated tests were needed.

Issue #694 remains open. Its body now includes the commit, a completed covariance
and DBA validation status, RMS normalization, NS/tune/covariance tables,
finite-bunch distinction, test results and explicit scope limits. Previous content
and restrictions were preserved; the old latest validation is retained as history.
The update was read back and verified byte-for-byte against the prepared body.
Overlapping elements remain deferred; the overlap guard is unchanged.

## Implementation and scope

Five files committed:
- src/Algorithms/SpaceChargeMap.cpp: factor-based symmetric covariance transport.
- src/Algorithms/SpaceChargeMap.h: numerical method and density-normalization Doxygen.
- unit_tests/Algorithms/TestSpaceChargeMap.cpp: general correlated shear regression.
- unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp: input-free native DBA cell fixture,
  independent KV oracle, direct kick checks and NS/length scans.
- unit_tests/Algorithms/CMakeLists.txt: normal one/two-rank registrations.

UniformEllipsoid coasting-KV RMS equivalent current:
I=3*abs(Q)*beta*c/(5*sqrt(5)*sigma_z_lab). GaussianRms:
I=abs(Q)*beta*c/(2*sqrt(pi)*sigma_z_lab). Q stays fixed within each pass.
Actual native DBA transport exposed about 1251 eps covariance asymmetry versus
an unchanged 64 eps check. The correction reuses Cholesky L and forms the
symmetric Gram product (M*L)*(M*L)^T; input symmetry/output SPD checks remain.

At 1000 A equivalent current and sigma_z=.1 m, NS=16 gives transverse six-cell
equivalents Qx=.6637897208553630,Qy=1.6512289748076912. Coasting KV reference:
.6637920064424928 / 1.651228326093787. Covariance refinement ratios:
4.06871,4.01439,4.00319. A separate length scan checks the finite-bunch limit.
This is one native cell and transverse phase comparison, not a periodic finite-
current 6D MATCH solve or complete finite-bunch six-cell tracking/eigenanalysis.

## Validation

193/193 CTest targets passed, 17 two-rank targets, 75.26 s; no target skipped.
Five existing conditional GTest skips are documented explicitly in #694; no new
regression skipped. Full Release/OpenMP Clang21.1.8 build and Doxygen passed with
zero warnings. Formatting/diff checks passed. Cross-rank covariance/Jacobian/
phase agreement is exact. Original DBA inputs/maps are unchanged. CPU tested;
GPU hardware not run. No production physics or acceptance tolerance changed.

## Evidence and next work

RESULTS.md, publication.json, result.json and review.patch describe the final
published state. Original pre-publication result is archived separately.
Issue before/after snapshots, exact published body, remote/PR confirmation,
CTest/JUnit logs, hashes, CSVs and PNG/PDF figures are retained here.
collect_results.mjs supports rerunning extraction before or after publication.
All Markdown remains under the PR documents directory; no Python was used.

Periodic finite-current covariance matching, the longitudinal constraint and
MATCH command wiring remain future work. Keep overlapping elements deferred.
