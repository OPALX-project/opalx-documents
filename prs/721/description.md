## Purpose

A continuous SwissFEL injector run needs the original S-band travelling-wave tables and a self-consistent space-charge force at each RK4 stage. A separate magnetic image switch lets a user reproduce the ASTRA 2D comparison convention. Existing inputs retain their defaults.

## Model and scope

* `TRAVELINGWAVE` defaults to `RECONSTRUCTION="FOURIER"` and `RADIALEXPANSION="CUBIC"`. Use `RADIALEXPANSION="LINEAR"` for on-axis longitudinal and linear transverse fields. The optional `RECONSTRUCTION="ASTRA"` also requires `MODE=1/3` and `NUMCELLS=3n+1`. The ASCII map starts with `a b 1 3` and tabulates positions in metres. The body starts at the first marker. The entrance extends upstream from that point. `ASTRASMOOTH` defaults to zero passes. Each rank prepares a host table once and copies the coefficients to the Kokkos execution space. The reference particle and particle kernel use the same interpolation rule.
* For `FIELDSOLVER, TYPE=AXISYMMETRIC`, `RK4_STAGE_SOLVES=TRUE` deposits and solves at the initial state, both distinct midpoints and the final trial state. The conducting plane stays at the source's laboratory `R0Z`. Image lifetime, population and diagnostics advance once per outer step. This requires RK4 and disabled field reuse. The default holds the initial field.
* With a cathode enabled, `ASTRA_IMAGE_BPHI=TRUE` derives the magnetic field from the total interpolated radial electric field using the bunch velocity. The default uses the opposite velocity for the image. The electrostatic boundary and cutoff are unchanged. Use this switch for comparisons with ASTRA 2D.
* The gun RF and solenoid models are unchanged. R–Z still uses a single axial boost and does not support named velocity bins.

## Numerical and parallel considerations

Each eligible four-solve step repeats three additional sets of reductions, charge deposition, annular field calculation, transfers and gathers. Fractional birth weights stay fixed within the outer step. Fourth-order convergence during emission has not been established. The change does not impose a new conservation or reproducibility guarantee. Floating-point reductions may differ across MPI layouts and devices. No existing numerical test tolerance was relaxed.

## Validation

* macOS arm64, Release, LLVM 21, OpenMP, IPPL 3.6.0. All ten focused CTests passed, including the two-rank R–Z and RK4 cases. The tests exercise native fields and particle phase, malformed maps, radial order, configuration errors, a receding charge above a fixed conducting plane and both magnetic conventions.
* The 10,000-particle SwissFEL worked input passed `--parse-only`. The input, four field maps and source records are maintained separately from this source PR.
* clang-format 21.1.8 and `git diff --check` passed.
* Nine adjacent OpenMP CTest targets passed, including the solenoid, standing-wave cavity and annular solver. An optional cyclotron subtest skipped because the external PSI field map was absent.
* Merlin6, CUDA 12.9.1, GCC 14.3, Open MPI 5.0.10, IPPL 3.6.0. All eight focused CUDA CTest targets passed in 2.03–14.50 s, including the two-rank R–Z and RK4 targets on two A100s. The staged sources preceded clang-format 21.1.8. Formatting them reproduces the submitted source.
* Continuous 200 pC, 10,000-particle SwissFEL replay on eight OpenMP threads and separately on one A100. A 30 × 135 R–Z mesh, 631 steps of 1 ps with comparison images, then 10 ps without images. Both retained all particles over 5,586 updates and 22,336 solves. At 15 m the rms sizes were 162.831 and 234.388 µm and the projected normalized mechanical emittances were 0.331936 and 0.340104 mm mrad. Across six stations, sizes, emittances, kinetic energy and rms energy spread differed from the earlier OPALX reference by less than 8 × 10⁻¹¹ percent on either backend. This checks reproducibility of this discrete model. Physical accuracy and timestep convergence remain open.
