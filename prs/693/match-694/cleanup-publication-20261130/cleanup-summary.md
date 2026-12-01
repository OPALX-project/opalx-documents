@MichZampetakis, the Part 1 cleanup is pushed in separate commits:

- [6b9f771b899d](https://github.com/OPALX-project/OPALX/commit/6b9f771b899dd0e923c5cf3184273513dda3d031): shared protected atomic COF/MATCH output, with alias and permissions regressions.
- [4506d34fbc9d](https://github.com/OPALX-project/OPALX/commit/4506d34fbc9d3b71663538ad16cbdd6444a78644): return accepted KV diagnostics instead of repeating the eigensolve and phase ordering.
- [3f3abd06fafb](https://github.com/OPALX-project/OPALX/commit/3f3abd06fafb71ce87aa66f397ead231b5516ab6): prepare and validate sampling data once before allocation; preserve separate Gaussian and KV draws.
- [80b13f5dc69a](https://github.com/OPALX-project/OPALX/commit/80b13f5dc69a387d25a675c234155cdbece44adc): apply instantaneous KV force below MINBINEMITTED and reject unresolved covariance; regression checks the independent nonzero four-particle force, including empty MPI ranks.
- [64334b2425ee](https://github.com/OPALX-project/OPALX/commit/64334b2425eed98a39bd5d7f07d963c4a0683d35): keep unintegrated 6D/finite-bunch prototypes and their numerical studies in test-only support; retain coasting reference slicing and chart support.
- [596828bc27d0](https://github.com/OPALX-project/OPALX/commit/596828bc27d0c294c791804e1c7e5834391c2feb): reject stale live lattices at TRACK/RUN handoff, with same-name edit, fresh-result recovery and immutable-map lifetime regressions.
- [899ee1893f7a](https://github.com/OPALX-project/OPALX/commit/899ee1893f7ac387f01521e87c58e91342194002): document Part 1 scope and remove the moved prototype header from production Doxygen inputs.

Combined cleanup validation, Clang 21.1.8/OpenMP, two threads per rank and the existing MPI launch patterns:

| Configuration | All CTest targets, including MPI | Suite wall time | Slowest of the 59 MATCH-related targets |
|---|---:|---:|---:|
| Release | 211/211 passed | 78.23 s | 3.87 s |
| Debug | 211/211 passed | 280.77 s | 25.99 s |

Two existing targets outside the MATCH set exceed 30 s in Debug: TestFFT2D5Numerics (70.42 s) and TestCartesianPIC3DAlgorithms (36.93 s); both pass. The existing conditional OrbitThreader benchmark skip is unchanged. Numerical tolerances, timeouts and MPI launch patterns are unchanged. Compiler warnings, formatting, whitespace checks and focused Doxygen are clean. The final scope commit changes documentation only; numerical source/test identity was checked against the validated cleanup.

The bounded native DBA check at 1000 A, NS=16 and 256 particles completes COF, MATCH, sampling and one tracking step on one/two ranks, with identical COF/MATCH JSON. It is a setup/first-step check, not a new one-turn or population-scale validation. CUDA/HIP/SYCL confirmation remains for CI.

Part 1 claims fixed-energy transverse optics and the benchmarked negligible-momentum-spread coasting KV regime. Periodic dispersion and population-scale boundary-refinement accuracy/work validation remain deferred to MATCH Part 2. The default refinement policy has not changed, and separately prescribed longitudinal widths do not establish longitudinal equilibrium. Thank you for the separate 24-turn negligible-spread tracking study; those are your reported results, distinct from the local checks above.
