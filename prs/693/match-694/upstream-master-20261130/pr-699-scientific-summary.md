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

- Release and Debug each pass **199/199 CTest targets**, including **20 two-rank MPI targets**. Seven existing conditional GTest skips are unchanged. Formatting and Doxygen checks pass.
- DBA tracking at **0, 100 and 1000 A**, on one and two MPI ranks, retains all **256 particles** for one revolution. The maximum emittance change relative to the initial sampled distribution is **0.06076%**.
- Slice refinement confirms second-order convergence against an independent KV reference. Sampling tests show the expected $N^{-1/2}$ covariance convergence.

Validation refers to [5b386eb0a](https://github.com/OPALX-project/OPALX/commit/5b386eb0ad917ba61acb3f36bdaf3aaa3ec309d0). CUDA/HIP/SYCL validation remains pending CI. See [#694](https://github.com/OPALX-project/OPALX/issues/694) for the method, input examples and detailed results.
