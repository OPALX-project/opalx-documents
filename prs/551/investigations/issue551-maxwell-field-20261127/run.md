# Reproduce the standalone validation

Work directory: /Users/adelmann/git/opalx/output/issue551-maxwell-field-20261127

Python environment: /Users/adelmann/.venv-h6

The scripts use the unchanged archive extracted at:
/Users/adelmann/git/opalx/output/issue551-r34-20261127/opalx-551-reproduction

The original archive is:
/Users/adelmann/Downloads/opalx-551-reproduction.zip

Every supplied SHA256SUMS entry is checked before the main validation.
No script overwrites the archive, saved outputs or source decks.
The bundle's OPALX revision is c20fbbdce74d4b1c92f8ad32f1955a7950d47f17.
The original Python field is imported only for comparison.
The new field and analytic variational tracker are independent implementations.

From /Users/adelmann/git/opalx:

~~~sh
~/.venv-h6/bin/python output/issue551-maxwell-field-20261127/validate.py > output/issue551-maxwell-field-20261127/validation.log
~/.venv-h6/bin/python output/issue551-maxwell-field-20261127/extended_checks.py > output/issue551-maxwell-field-20261127/extended_validation.log
~/.venv-h6/bin/python output/issue551-maxwell-field-20261127/plot_validation.py
~~~

Main files:

- field_model.py: stable complex Enge field, scalar potential, exact Cartesian
  Jacobian, formal Taylor coefficients, Lorentz ray tracker and event-corrected
  seven-state variational integration; no production dependencies.
- validate.py: checksum, pole, Maxwell, Taylor, overlap, bundle-map, independent
  full 6x6 finite-difference, bend-sign and nonlinear checks.
- extended_checks.py: coordinate covariance, tilted normals, field/geometry
  curvature separation and nonlinear step refinement.
- plot_validation.py: publication-quality PNG/PDF/SVG figure.
- DERIVATION.md: model, derivation, results and limitations.
- validation.json and extended_validation.json: final machine-readable checks.
- checks_partial.json: durable intermediate results if a run fails later.
- full_maps.json and matched_path_map.json: reference states, section data and
  both slope and canonical 6x6 matrices.
- finite_difference_maps.json: independently integrated derivative matrices.
- maps_summary.csv, field_grid.csv, cartesian_derivatives.csv,
  taylor_convergence.csv, nonlinear_comparison.csv: numerical tables.

Geometry: radius 2 m; bend angle 30 degrees; 1 m upstream and downstream nominal
drifts; gap cases 0.2, 0.02 and 0.002 m. The general field formula supports
arbitrary horizontal face normals, but the bundle benchmark is E1=E2=0.
The Lorentz tracker uses the bundle electron momentum p/(mc)=490.23677597553325.

Integrator: SciPy DOP853, relative tolerance 2e-12, absolute tolerance 2e-14.
Maximum path steps: profile width/5 and width/10 for map convergence;
width/10 and width/20 for nonlinear convergence. Independent finite-difference
amplitudes: 1e-5 and 5e-6 in position [m], slope, zeta [m] and momentum deviation.
Map perturbations all stop on the same output plane at their own arrival times.
The optional nominal-path mode stops only the reference at nominal path, then
constructs a common plane perpendicular to its momentum.

Maximum-entry map and trajectory summaries use a 1 m scale for length variables
and a unit scale for normalized momentum variables. Individual CSV entries retain
their own units. Field derivative errors are normalized by the larger of
1/m and the maximum analytic Jacobian entry magnitude.

Acceptance bounds in the standalone checks are independent of production
tolerances. They check algebraic identities, integration convergence and
independent calculations. Actual observed errors are reported in DERIVATION.md.
No production tolerance was changed.

The main and extended validation scripts were run successfully. Both result
files report all_checks_passed=true. No new native MPI run was needed for this
serial standalone candidate; the preceding investigation checked one/two-rank
behavior of unchanged OPALX. No MAD-X/COSY executable was run in this task.

The figure was rendered and visually inspected. Fontconfig cache warnings from
the initial figure run were resolved by local temporary cache configuration.
The new scripts were reviewed and compiled with py_compile.

The pole search uses conservative branch bounds with double-precision polynomial
roots, not validated interval arithmetic. For numerical certification stronger
than this study, use interval root enclosures before enforcing an aperture bound
close to a pole. Default-profile poles lie only 0.02517 g beyond the half-gap.

The exact formula uses analytic tails rather than the bundle's min envelope and
hard support clipping. It is a local field model, not a globally localized magnet.
Strong-overlap configurations and full physical-aperture profile fits require
additional admissibility checks; see DERIVATION.md.
