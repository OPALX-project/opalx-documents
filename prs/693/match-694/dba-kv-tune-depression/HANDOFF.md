# DBA KV reference — complete

## Goal and assumption

Start with an analytic KV tune-depression reference for the existing DBA.
An optional model question was asked; no answer arrived during the work.
The stated assumption is classical transverse coasting KV, with current
as a parameter. The 1 fC / 1 nm test bunch is not reinterpreted.

## Changes

Only standalone analysis artifacts in this directory were added. OPALX at
/Users/adelmann/git/opalx-match remains clean at published commit
e7d1fe5d452c5335e8b514a463ac9b6beb00acc8. Ring inputs are untouched.
No commit, push, PR comment or production API change was made.

- kv_reference.cpp: independent C++20 envelope and particle-map diagnostic.
- check_reference.R: independent matrix eigenvalues and resolution checks.
- plot_reference.gp: PNG/PDF scientific figure, visually reviewed.
- RESULTS.md: equations, units, conventions, results, limits and reproduction.
- CSVs, logs, figures and provenance: numerical evidence.

## Results and checks

All diagnostic checks pass at 10, 5 and 2.5 mm steps over 101 currents
from 0 to 10000 A. Analytic bare tunes 0.770107569133 / 1.689536397020
agree with native OPALX within 3.3e-10. Section covariance agrees within
7.83e-9 relative. Weak-current slopes [per A]: -1.109258383e-4 / -3.981154992e-5.
At 1000 A, tune ratios are 0.861947 / 0.977326. High currents are formal
tests because the input uses 250 MeV electrons. Collective envelope instability
appears at the sampled 9600–10000 A points; particle tunes alone do not
establish stability. RK4 refinement is fourth order. Particle/covariance,
finite-difference variational, analytic-limit and independent R checks pass.
Details are in RESULTS.md and checks.log. Production tests were not rerun for
these serial analysis files; native comparison data was already verified on
one and two ranks in the preceding all-ring task.

## Next step

Review this reference with the user, then compare TPS kicks and NS convergence
after defining a consistent coasting-limit density normalization or a separate
finite 3D ellipsoid benchmark. UniformEllipsoid in production is not classical
2D KV. Finite-bunch longitudinal constraints and overlaps remain deferred.
