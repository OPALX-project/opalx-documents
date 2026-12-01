This PR adds transverse KV beam matching to OPALX. `COF` determines the reference orbit; `MATCH` calculates the periodic transverse covariance at prescribed beam current and normalized rms emittances [m]. The solver iterates the covariance and space-charge forces until

$$
\Sigma = M(\Sigma)\,\Sigma\,M(\Sigma)^{T},
$$

where $M$ is the one-turn transport matrix and $\Sigma$ is the four-dimensional transverse covariance.

`NS` specifies the number of longitudinal slices per element or drift section. Within each slice, the beam is transported through the lattice fields for half the slice length, receives a KV space-charge kick, and traverses the remaining half. The kick uses the rms beam sizes at the slice midpoint. This is second-order Strang splitting. The linear transport matrices are calculated by finite differences of trajectories integrated through the element fields.

`DISTRIBUTION, TYPE=KV, MOMENTS=...` samples the matched transverse distribution; longitudinal rms widths are specified separately. Particles are then tracked through one revolution with OPALX's particle integrator. `FIELDSOLVER, TYPE=KV` calculates transverse space-charge forces from the evolving beam moments and the prescribed current.

### Scope

One fresh bunch, one beam and one source in a static magnetic RING with uncoupled transverse motion. Part 1 covers fixed-energy transverse optics and the negligible-momentum-spread coasting KV regime used by its benchmarks. Longitudinal rms widths remain user inputs, not longitudinal equilibrium.

`MOMENTS` does not include periodic dispersion correlations for finite momentum spread. A small 4D matching residual therefore does not establish periodicity of the projected finite-spread bunch covariance. The section/common-time conversion is separate from periodic dispersion. Periodic dispersion and population-scale boundary-refinement accuracy/work validation are deferred to [MATCH Part 2 (#701)](https://github.com/OPALX-project/OPALX/issues/701). Default all-particle boundary refinement is still enabled for eligible KV runs; this cleanup does not establish its scalability or change that policy.

Gaussian space-charge matching, finite-bunch 6D equilibrium, RF matching and overlapping elements remain deferred.

### Validation

- Cleanup published through [899ee1893f](https://github.com/OPALX-project/OPALX/commit/899ee1893f7ac387f01521e87c58e91342194002): **211/211 CTest targets pass in Release and Debug**, including MPI, in **78.23 s / 280.77 s**. All **59 MATCH-related targets** remain below **30 s locally**, maximum **3.87 s Release / 25.99 s Debug**. Two existing tests outside the MATCH set exceed 30 s in Debug: `TestFFT2D5Numerics` (70.42 s) and `TestCartesianPIC3DAlgorithms` (36.93 s); both pass. Compiler warnings, formatting, whitespace checks and focused TPS/optics Doxygen are clean. The final scope/Doxygen commit changes documentation only; numerical sources and tests match the validated cleanup.
- Native DBA validation of the cleanup completes COF, MATCH, sampling and **one tracking step** at 1000 A, NS=16 and 256 particles on one/two MPI ranks. COF and MATCH JSON outputs are identical across rank counts. This is a setup/first-step check, not a new one-turn or population-scale performance result.
- Earlier DBA tracking at **0, 100 and 1000 A**, on one and two MPI ranks, retains all **256 particles** for one revolution. The maximum emittance change relative to the initial sampled distribution is **0.06076%**.
- Slice refinement confirms second-order convergence against an independent KV reference. Sampling tests show the expected $N^{-1/2}$ covariance convergence.

Test runtime is reduced through a smaller command-test ring, geometric scaling of the DBA fixture, separate numerical studies and CTest CPU reservations. Regression checks, numerical tolerances and MPI launch commands are retained.

CUDA/HIP/SYCL validation remains pending CI. See [#694](https://github.com/OPALX-project/OPALX/issues/694) for the method, input examples and detailed results.
