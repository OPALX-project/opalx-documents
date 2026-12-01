`MATCH` calculates a periodic transverse beam covariance about the reference orbit found by `COF`:

$$
\Sigma=M(\Sigma)\,\Sigma\,M(\Sigma)^T.
$$

Here $\Sigma$ is the four-dimensional transverse covariance and $M$ is the one-turn transport matrix, including space charge when requested.

## Implemented

- **Matching:** named zero-current transverse MATCH and self-consistent transverse KV MATCH at fixed current, with prescribed normalized rms emittances in metres (without pi), diagnostics and JSON output.
- **Integration:** `NS` specifies the number of steps per element or drift section. Each step comprises half-length lattice transport, a KV kick evaluated from the midpoint rms beam sizes, and the remaining transport: second-order Strang splitting.
- **Distributions:** `MOMENTS=...` initializes `MULTIVARIATEGAUSS` from a zero-current MATCH or `KV` from a KV MATCH. Longitudinal rms widths remain user-defined; transverse widths and all input correlations are overwritten.
- **Tracking:** OPALX integrates particles through the element fields. The KV solver calculates transverse space-charge forces from the evolving beam moments and prescribed current.
- **Numerical tools:** analytic 3D tensors for uniform ellipsoids and Gaussian rms models; 6D coordinate transformations, TPS kicks, covariance transport, and stable-mode analysis and normalization.

The initial application is **one fresh bunch, one beam and one source in a static magnetic RING**, excluding emission and restart. KV matching assumes uncoupled transverse motion and a coasting beam at fixed reference energy. Longitudinal equilibrium is not calculated.

## Validated

- At [53aaf57c0b](https://github.com/OPALX-project/OPALX/commit/53aaf57c0b6052f9fe8bc7a24a72e37816ed8d8e), all **59/59 MATCH-related CTest targets** pass in Release and Debug, including **24 two-rank targets each**. Every target is below **30 s locally**: maximum **24.66 s Debug / 3.48 s Release**; total suite time **116.50 s / 17.77 s**. One existing conditional benchmark skip remains. Formatting checks pass.
- Numerical regressions cover the tensors, coordinate conversions, kicks, covariance propagation and 6D modes. KV integration shows second-order convergence; separate sampling tests show $N^{-1/2}$ covariance convergence.
- DBA at **0, 100 and 1000 A**, on one and two ranks: all **256 particles** complete one revolution. Maximum emittance change relative to the initial sample: **0.06076%**.
- PSI Ring, **72 MeV, zero current**: COF/MATCH on one and two ranks; a separate **4,096-particle** run completes one revolution without losses.

These particle studies preceded the latest master merge; they do not establish high-population or multi-turn stability.

Test runtime is reduced through a smaller command-test ring, geometric scaling of the DBA fixture, separate numerical studies and CTest CPU reservations. Regression checks, numerical tolerances and MPI launch commands are retained.

## Still missing

- Gaussian space-charge matching; analytic particle tracking for Gaussian and finite-bunch 3D models.
- Coupled KV matching and finite-bunch 6D matching. Cyclotron radial–longitudinal matching also requires a longitudinal constraint and appropriate periodic coordinates.
- Overlapping-field treatment and remaining cyclotron sector-boundary ownership cases.
- Collective envelope-stability analysis, independent field-solver comparisons, and larger-population/multi-turn tracking validation.
- Broader source/reference, particle-count, rejected-configuration and checkpoint tests; User Guide and example publication; CUDA/HIP/SYCL validation.

See [PR #699](https://github.com/OPALX-project/OPALX/pull/699) and the discussion below for implementation details and numerical results. **This issue remains open.**
