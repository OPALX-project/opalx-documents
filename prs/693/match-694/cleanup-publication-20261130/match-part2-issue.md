Follow-up to #694 and Part 1 PR #699. This issue tracks two deferred review findings: [periodic dispersion](https://github.com/OPALX-project/OPALX/pull/699#discussion_r4736671054) and [population-dependent boundary-refinement cost](https://github.com/OPALX-project/OPALX/pull/699#discussion_r4736715943).

Part 1 covers fixed-energy transverse optics and the benchmarked negligible-momentum-spread coasting KV regime. Its section/common-time coordinate conversion does not supply periodic dispersion. Passing unit tests and small-population tracking studies establish neither finite-spread matching nor scalable boundary refinement. The Part 1 cleanup does not change the default refinement policy.

## Periodic dispersion and the MOMENTS launch

With relative momentum deviation $\delta=(p-p_0)/p_0$, write the linear section return as

$$\xi_{n+1}=M\xi_n+b\delta,\qquad (I-M)D=b.$$

Here $\xi=(x,p_x,y,p_y)$ uses metres and mechanical momentum normalized by $mc$, consistently with COF. For a zero-current launch, sample $\xi=\xi_\beta+D\delta$, so

$$\Sigma_\perp=\Sigma_\beta+DD^T\sigma_\delta^2,\qquad
\operatorname{Cov}(\xi,\delta)=D\sigma_\delta^2.$$

- [ ] Compute and retain periodic dispersion in the same fixed section as COF, keeping physical magnet fields fixed during momentum perturbations. Check conditioning, derivative-step convergence and the dispersion residual.
- [ ] Include the required correlations in MOMENTS sampling, consistently with the section/common-time conversion. Distinguish betatron covariance/emittances from projected finite-spread moments; retain the prescribed longitudinal-width convention.
- [ ] For finite-current coasting KV, quantify and document the negligible-spread regime. Dispersion also changes the projected density and self-field; adding a zero-current launch correction alone does not establish a self-consistent finite-spread KV equilibrium. Specify any supported extension and reject unsupported configurations explicitly. Current sampling requires positive SIGMAPZ; zero is not an existing workaround.

Acceptance: analytic C++ map/covariance regressions with known dispersion, including singular or poorly conditioned cases; native one-turn comparisons of negligible-spread and finite-spread samples, checking cross-correlations and projected covariance. Reproduce the reported three-bend case: 4,096 particles, 0.2% RMS momentum spread, and horizontal RMS growth from approximately 24 to 281 micrometres despite a small 4D matching residual. These are reviewer-reported observations, not an independently reproduced result here. Check statistical and integration convergence on one and two MPI ranks. No full longitudinal equilibrium is implied.

## Population-scale boundary-refinement validation

The current KV path can subdivide a collective step when any particle crosses field support, repeating moment and force evaluations. More particles can introduce more distinct crossing events. The reviewer stopped a 4,096-particle default run after 12 s near the first hard edge; the fixed-step comparison completed its turn. Preserve these as separate accuracy and work questions.

- [ ] Publish runnable `COF → MATCH → distribution → RUN` inputs, starting from the existing DBA KV example, with recorded machine, current, NS, DT, seed, population and rank count.
- [ ] Compare global all-particle refinement with fixed-step DT refinement over increasing populations, including 256 and 4,096 particles and a larger case.
- [ ] Record accepted substeps, rejected trials, collective force evaluations, wall time, losses and section covariance/emittance closure. Compare repeated seeds where sampling noise matters.
- [ ] Establish explicit accuracy and work budgets, separate sampling, matching/splitting and tracking errors, and choose/document the default refinement policy from this evidence. Completing a turn or retaining all particles alone is insufficient.

Native input-deck experiments remain outside `unit_tests`, using input files and field maps; no Python scripts in the ring example directory. Small numerical regressions remain self-contained C++ fixtures. Keep each MATCH unit-test target below 30 s, use the existing MPI launch patterns, and do not relax tolerances or timeouts to obtain acceptance. Record one/two-rank and relevant CI-backend results.

Initial scope remains one fresh bunch, one beam and one source in a static magnetic RING. Overlapping elements remain deferred. RF-bucket longitudinal matching is tracked separately in #542; broader FFA boundary-convergence work is related to #666.
