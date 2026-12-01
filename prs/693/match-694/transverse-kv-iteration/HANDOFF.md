# Transverse KV outer iteration — committed, pushed and issue updated

## Completed request and publication

Implementation, regression validation, user review and requested publication are
complete. No pending process or approval remains. No additional source edits or
repeated tests were needed during publication: all committed blobs exactly match
the successful full-suite SHA-256 snapshot.

Checkout: /Users/adelmann/git/opalx-match
Branch: 694-add-named-match-command-part1
Commit: 69763c5b735bcf6e3375624e7b9aa32a489f0cb9
Parent/base: cf5344e8b3d35edc4a90a04293c13d9cedf5c231
Title: Add fixed-current transverse KV covariance iteration

Normal push succeeded. Remote branch and PR #699 head both match the commit.
OPALX working tree is clean. Issue #694 remains open; its body was updated and
read back byte-for-byte against the prepared file. Implementation status now
separates completed host coasting-KV matching from pending finite-bunch 6D matching,
collective stability and MATCH command wiring. Overlaps remain explicitly deferred.

## Eight source/build/test files committed

- src/Algorithms/TransverseKvMatcher.h/.cpp: new host coasting model and outer solve.
- src/Algorithms/MatchedCovariance.h/.cpp: reference-free canonical entry/shared core.
- src/Algorithms/CMakeLists.txt: source/header registration.
- cmake/Doxyfile.tps.in: focused API documentation.
- unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp: seven new regression cases.
- unit_tests/Algorithms/TestMatchedCovariance.cpp: linear-entry equivalence regression.

## Design and scope

Uncoupled transverse 4D coasting KV at fixed current, reference energy and normalized
x/y emittances, aligned sections and zero normal B. Caller supplies static fields
and explicitly identifies equivalent local entrance/exit coordinates. No inferred
orbit closure, lattice symmetry, longitudinal equilibrium or collective stability.

Reuse actual NS external half-map snapshots. Extract raw section-slope transverse
blocks at fixed delta/arrival and convert to p/(mc); cropping the full canonical
6D map would impose a different longitudinal gauge constraint. The midpoint TPS
kick uses K=2*I/(I_A*U^3), Sx=K/[2*X*(X+Y)], Sy similarly, and h*U*S. No arbitrary
sigma_z, charge conversion or longitudinal reset. Full 3D transport is unchanged.

The existing linear covariance calculation supplies each frozen-map inner solve.
Damped Twiss beta/alpha updates preserve prescribed actions; seeds may supply
rescaled SPD shapes. Plane labels survive reversed positive-imaginary phase order.
Both periodic/update residuals must pass and a fresh final pass is mandatory.
Defaults .5 damping/max128/1e-8 residuals. Failure statuses publish no solution.
No production MPI collective, device kernel or MATCH parser change was introduced.

## Results / validation

1000 A: NS2/4/8/16/32 converge in23 iterations. Periodic residual ~9.57e-9,
update ~5.94e-9. Covariance errors versus independent continuous KV:
3.04377e-4,7.59636e-5,1.89817e-5,4.74344e-6,1.18435e-6.
Refinement ratios4.00688,4.00195,4.00166,4.00511 (orders2.00060–2.00248).
At NS32: Qx=.6637913673002341,Qy=1.6512284918181541; independent reference
.6637920064424928 /1.651228326093787. Errors6.39e-7 /1.66e-7.
100 A NS16:22 iterations, residual6.13e-9; independent comparison also passes.

193/193 CTest targets PASS, 17 two-rank targets, 75.02s, no target skips.
Eight new regression definitions exercised on one/two ranks. Seven existing
conditional GTest skips, none new. Counts come from complete retained LastTest.log;
JUnit truncates successful stdout at1024B and earlier identified only five cases.
The issue now explicitly clarifies that incomplete earlier case-skip summary.

Full Release/OpenMP Clang21.1.8 build and Doxygen: zero warnings. Formatting and
diff checks pass. All8 published source hashes match the tested snapshot; original
DBA inputs unchanged. Exact cross-rank covariance/Jacobian/phases/residual/iteration
agreement. CPU/OpenMP/MPI tested, GPU hardware not run. No existing tolerance,
FD setting, tracker policy, overlap guard or timeout changed.

## Evidence and development notes

RESULTS.md, publication.json and result.json describe the published state; the
original pre-publication result is archived separately. Issue before/after/exact
body snapshots, remote/PR confirmation, full/focused CTest logs, JUnit/inventory,
hashes, CSV, reviewed figures and review.patch are retained here. collect_results.mjs
supports pre/post publication extraction. All Markdown remains under prs/693.

An initial fixture compile used .front() on a set; fixed before valid new-test runs.
focused-first.log used old binaries and is not evidence for new code. Final built
logs/full run are authoritative. Numerical extraction was fixed for JUnit output
truncation without modifying source or rerunning tests. No Python was used.

## Next

Await the user's next scope decision. Collective envelope stability/strong-current
continuation, coupled transverse or finite-bunch 6D matching, longitudinal constraints
and MATCH wiring remain separate work. Keep overlapping elements deferred.
