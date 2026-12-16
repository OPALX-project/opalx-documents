# Validity/support work authorized on 4 December 2026

The user asked what work should come next, confirmed that no new production C++
test directory was needed yet, and instructed: “ok go as suggested”.

The agreed scope was the existing standalone Python setup: establish aperture
and pole margins, a criterion for rejecting overlapping fringes, and a quantified
treatment of tails/support. Production field changes were not part of this work.

The work is complete in ../validity-support-20261204/report.md, with derivations,
source, data and verification. The provisional contract uses an actual-state/query
domain |y|<=.45g, a declared radial beam tube with a separated flat core, and
vector-potential tail transitions. That construction preserves divergence and
bounds its curl residual; it is not an exact vacuum field through the finite
support transitions.

The analytical and numerical checks pass. Full-map support differences are
below the numerical comparison floor; physical validity near real pole surfaces
and an external matched-species full map remain open. The exact analytic
standalone field and original bundle remain the references.

The numerical scope and acceptance budgets are documented study choices, not
new production defaults or loosened tolerances. No C++ test directory,
production field edit, commit, push or GitHub comment was made.
