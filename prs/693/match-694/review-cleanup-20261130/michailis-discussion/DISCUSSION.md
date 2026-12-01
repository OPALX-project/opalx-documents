# PR 699 review discussion

Read-only review of MichZampetakis's review 6109005698 and comment 7273543996. PR head remains53aaf57c0; local seven-item cleanup is uncommitted and unpublished. No source changes or GitHub replies in this task.

Four inline findings: output overwrite4736652954; missing periodic dispersion4736671054; stale same-name lattice4736681275; default KV boundary refinement population cost4736715943. Output and stale-lattice guards are addressed locally with tests, not yet on PR. Dispersion and population-dependent refinement work are new outstanding concerns. The previous211/211 Release/Debug passes and bounded one-step smoke do not validate those concerns.

Code confirms launch covariance uses independent section transverse and longitudinal blocks, then the local section/common-time conversion. That Jacobian is not periodic dispersion. The4D fixed-energy matcher can be correct while projected transverse moments of a finite-momentum-spread sample fail to close.

Proposed zero-current linear remedy: delta=(p-p0)/p0, return xi_next=M*xi+b*delta. Solve(I-M)D=b in the same section, keeping physical magnet fields fixed during ray-momentum perturbations. Launch xi=xi_beta+D*delta; transverse covariance=Sigma_beta+D*D^T*sigma_delta^2 and cross covariance= D*sigma_delta^2. Apply the existing common-time conversion consistently. Test analytic maps, dispersion residual/conditioning/perturbation convergence, and native one-turn projected covariance at negligible/finite spread on one/two ranks. Fixed-energy4D mode actions are betatron actions; full6D longitudinal equilibrium is not asserted.

For finite-current coasting KV, dispersion broadens the projected density and affects the force closure; a zero-current dispersion correction alone does not make that self-consistent. Establish/document a validated cold-beam regime for thisPR; finite-spread KV is a separate model extension. Current code rejectsSIGMAPZ=0 through strict positivity/SPD checks, so it is not an immediate user workaround.

Boundary refinement accepts a global step only when no selected particle crosses support; any crossing can split the collective step and recompute global moments/fields. Larger samples can generate more crossing events. Existing local256-particle benchmarks already documented high cost (1000A two-rank archived run~424.5s); reviewer4096-particle result has not been reproduced in this discussion. Recommend opt-in all-particle refinement pending population-scale work/error validation, not an unvalidated switch to larger fixed steps. Use native population scans outsideunit_tests, measure accepted/rejected trials, collective force evaluations, wall time, losses, envelope/emittance closure and DT convergence. Small analytic tests remain C++ fixtures.

Runnable KV inputs already exist in /Users/adelmann/git/rings/match-test/dba-kv; reviewers need a versioned accessible copy plus reproduction settings and envelope/work results.

RF bucket top-level comment is a useful separate future longitudinal benchmark. Reported500MeV/c,60kV,h=4 tune0.008727 vs0.008750 and512-particle180-crossing width variation<=4.1% are reviewer-reported, not independently verified here. Inspect supplied input/data and section/phase/slip-factor/kick conventions before adoption. No stationary longitudinal MATCH or finite-current6D claim follows from that tracking example.

Recommendation order: preserve existing cleanup, implement zero-current dispersion and cold-KV restrictions/validation, then boundary-default/performance validation and public KV example; retain RF example separately for future longitudinal work. Discuss before implementing or publishing.
