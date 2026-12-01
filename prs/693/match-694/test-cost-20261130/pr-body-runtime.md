This PR adds transverse KV beam matching to OPALX. `COF` determines the reference orbit; `MATCH` calculates the periodic transverse covariance at prescribed beam current and normalized rms emittances [m]. The solver iterates the covariance and space-charge forces until

$$
\Sigma = M(\Sigma)\,\Sigma\,M(\Sigma)^{T},
$$

where $M$ is the one-turn transport matrix and $\Sigma$ is the four-dimensional transverse covariance.

`NS` specifies the number of longitudinal slices per element or drift section. Within each slice, the beam is transported through the lattice fields for half the slice length, receives a KV space-charge kick, and traverses the remaining half. The kick uses the rms beam sizes at the slice midpoint. This is second-order Strang splitting. The linear transport matrices are calculated by finite differences of trajectories integrated through the element fields.

`DISTRIBUTION, TYPE=KV, MOMENTS=...` samples the matched transverse distribution; longitudinal rms widths are specified separately. Particles are then tracked through one revolution with OPALX's particle integrator. `FIELDSOLVER, TYPE=KV` calculates transverse space-charge forces from the evolving beam moments and the prescribed current.

### Scope

One bunch, one beam and one source in a static magnetic RING with uncoupled transverse motion. Space charge uses the coasting-beam approximation. Gaussian matching, longitudinal equilibrium and overlapping elements remain deferred.

### Validation

- At [53aaf57c0b](https://github.com/OPALX-project/OPALX/commit/53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e), all **59/59 MATCH-related CTest targets** pass in Release and Debug, including **24 two-rank targets each**. Every target is below **30 s locally**: maximum **24.66 s Debug / 3.48 s Release**; total suite time **116.50 s / 17.77 s**. One existing conditional benchmark skip remains. Formatting checks pass.
- DBA tracking at **0, 100 and 1000 A**, on one and two MPI ranks, retains all **256 particles** for one revolution. The maximum emittance change relative to the initial sampled distribution is **0.06076%**.
- Slice refinement confirms second-order convergence against an independent KV reference. Sampling tests show the expected $N^{-1/2}$ covariance convergence.

Test runtime is reduced through a smaller command-test ring, geometric scaling of the DBA fixture, separate numerical studies and CTest CPU reservations. Regression checks, numerical tolerances and MPI launch commands are retained.

CUDA/HIP/SYCL validation remains pending CI. See [#694](https://github.com/OPALX-project/OPALX/issues/694) for the method, input examples and detailed results.
