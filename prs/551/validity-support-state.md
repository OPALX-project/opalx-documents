# Validity and support study — 4 December 2026

Status: completed. See validity-support-20261204/report.md and bounds.md.

Goal: establish provisional numerical aperture/pole, overlap and finite-support
criteria for the standalone fixed-profile pure-dipole SBEND candidate. No C++
changes and no new production C++ tests. Save all new evidence under prs/551.

Plan:
1. Quantify pole distance and field/Jacobian conditioning over the physical gap.
2. Derive a radial beam-tube separation criterion and verify it against direct
   field samples; distinguish Maxwell consistency from physical overlap validity.
3. Bound analytic tails, compare hard clipping with smooth scalar/vector-potential
   truncation, and test field, Jacobian and full-map errors.
4. Record a provisional validity/support specification and unresolved physical
   limits; update archive catalogue and replay checks.

Current decisions: preserve old snapshots; add a separate standalone study. A
finite-support nontrivial vacuum field cannot be exact everywhere. Investigate
retaining divergence exactly through a vector-potential transition and quantify
its curl residual; retain exact analytic field as reference. Numerical acceptance
budgets will be stated explicitly and are not changes to production tolerances.

Results: actual-state/query vertical domain .45g; pole margin .07517g.
Radial overlap rule (rho-a_x)*sin(|theta|/2)>2.35g. Recommend quintic
vector-potential transitions inward2.1--2.35g/outward3.4--3.9g.
Two-face analytic field bound2.45e-17B0, g*Jac bound5.14e-15B0,
g*curl bound3.15e-16B0 across |y|<=.5g. Divergence preserved analytically.
Actual queries reach .443427g for the .425g launch. Max map difference1.25e-14
versus step-comparison1.66e-12, not a claim of physical 1e-14 accuracy.
Files: new support_model.py, study.py, verify-study.py, report.md, bounds.md,
plot-study.py and generated CSV/JSON/figures/output; root archive state,
readme/catalogue/replay updated. Earlier investigation snapshots unchanged.
Checks: aperture and overlap scans, polynomial bounds, scalar/vector comparison,
32/64-point quadrature, full6x6 maps at three gaps, nonlinear paths/refinement,
independent FD derivatives/joins/integrals/bend signs. All pass.
Initial failure: mild negative control gave7.06e-8 versus guessed1e-6 contrast;
stronger control gives1.71e-4. No accuracy budget or production tolerance loosened.
Limits: provisional numerical guard, no physical pole-surface validation,
bounded finite-support vacuum approximation, sector local-tube separation rule.
Next: external matched-species full-map evidence and native input/migration
contract before any C++ implementation. No production edits or remote posts.

Final review/checks: source and derivation reviewed; figure rendered and visually
inspected; py_compile and archive replay pass. Scoped catalogue verification
passes for all 105 issue551 assets, including provenance hashes and LFS coverage.
The full documents validator reports 5749 unrelated errors elsewhere and no
issue551 error; those files were not changed. OPALX working tree is unchanged
by this task. Numerical MPI checks are not applicable to this serial Python-only
study; production host/device/MPI validation remains a future-port requirement.
