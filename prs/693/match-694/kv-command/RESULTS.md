# COF → transverse coasting KV MATCH → KV sampling → native transport

Published in [27a4f6d1a862](https://github.com/OPALX-project/OPALX/commit/27a4f6d1a862d4d6ba4c33644d54262aeed897b6) from
`/Users/adelmann/git/opalx-match`, based on `69763c5b735bcf6e3375624e7b9aa32a489f0cb9`.
The MATCH branch is pushed and [#694](https://github.com/OPALX-project/OPALX/issues/694) records this stage and validation. The example inputs are in
`/Users/adelmann/git/rings/match-test/dba-kv`; this directory contains input files
only. Original DBA examples and field maps are unchanged. Overlaps remain deferred.

## Implemented interface and scope

```text
MATCHED: MATCH, ORBIT=ORBIT, SPACECHARGE=KV, CURRENT=1000,
    EMITTANCES_N={2e-6, 7e-6}, NS=16, OUTPUT="matched.json";
DIST: DISTRIBUTION, TYPE=KV, NPARTDIST=256, MOMENTS=MATCHED,
    SIGMAZ=1e-9, SIGMAPZ=4.9023677663749815e-6;
FS: FIELDSOLVER, TYPE=KV, CURRENT=1000;
```

- A successful COF retains independent prepared runtime occurrences, an empty
  initialization bunch, copied reference species and its integration controls.
  MATCH constructs actual external half-maps from that snapshot, not from later
  parser-lattice/BEAM edits. Failed COF/MATCH reruns invalidate stored results.
- KV matching uses normalized RMS **x/y plane** emittances [m], without pi.
  `MODEEMITTANCES_N` remains the ascending-phase convention of the original
  zero-current command; the two inputs cannot be mixed.
- `CURRENT` is an explicit positive coasting-current magnitude in amperes (zero
  is permitted for recovery tests). It is independent of `BCHARGE` and `SIGMAZ`.
  `NS` controls half-map/kick subdivision. `FDSTEP` and `RICHARDSON` independently
  control external-map differentiation; `MAXIT` and `DAMPING` control the outer solve.
- Result schema 2 exports the self-consistent frozen matrix, covariance, folded
  x/y particle eigenphases, convergence/evaluation counts and residuals. It does
  **not** infer full tune winding from the one-turn eigenvalues.
- Only a converged result is published. MPI receives typed numbers and JSON from
  rank zero; no polynomial is sent over MPI. Zero-current schema/API is preserved.
- Sampling requires one fresh injected source in a RING. The existing source,
  species/energy, emission, restart and MOMENTS-consumption restrictions remain.
  A KV MATCH must use a KV sampler and KV field solver with exactly the same current.
  This initial closure has no physical self E/B diagnostics and rejects spin.

## KV sampling

For a transverse section covariance `Sigma = L L^T`, draw `w` uniformly on the
sphere `|w|=2` in four whitened coordinates and return `xi=Lw`. Thus
`E[w w^T]=I`, `E[xi xi^T]=Sigma`, and the spatial transverse projection is a
uniform ellipse. This is the KV delta-shell measure, not Euclidean surface-area
sampling of an arbitrary ellipsoid, a filled 4D ball, or a product of two rings.

Hopf coordinates use a uniform fraction `f` and independent uniform phases:

\[
w=2(\sqrt f\cos a,\sqrt f\sin a,
       \sqrt{1-f}\cos b,\sqrt{1-f}\sin b).
\]

Longitudinal deviations are independent uniform marginals with prescribed RMS
widths. The inverse existing section-intersection Jacobian places the samples at
common laboratory time, including external magnetic-force arrival correlations.
Sample momentum includes the full orbit-local reference momentum `U+delta-pz`.
Input correlations are overwritten. No sample whitening or exact finite-sample
moment rescaling is applied. Every rank has a distinct stream, including the
standard default seed. Insufficient global capacity fails before any sample is created.

The KV surface/uniform-density distinction is described in the primary
[CERN KV reference](https://cds.cern.ch/record/322517/files/SI-INT-DL-70-5.pdf).
There is no assertion of a self-consistent 6D finite-bunch KV distribution.

## Consistent tracking force model

The native backend implements the same **transverse coasting RMS approximation**
as the outer solver, through the existing `SpaceChargeAlgorithm` factory/interface.
The transverse force uses the global central spatial covariance `C` on every solve.
Let `z_q` be the species charge number, `U=beta_0*gamma_0` the fixed reference
momentum in p/(mc), and

\[
\lambda=\operatorname{sign}(z_q)\frac{I}{\beta_0 c},\qquad
H=\frac{\lambda}{4\pi\epsilon_0\gamma_0^2}
   (C+\sqrt{\det C}\,I_2)^{-1}.
\]

The force per species charge is `H*(r_perp-mean(r_perp))`. It is supplied to the
existing pusher as **force-equivalent** transverse E, with B=0 and no longitudinal
force. These values are not physical electromagnetic self-field diagnostics.
For diagonal `C=diag(X^2,Y^2)` this gives

\[
H_{xx}=\frac{\lambda}{4\pi\epsilon_0\gamma_0^2X(X+Y)},\qquad
\Delta\pi_x=hU\frac{K}{2X(X+Y)}x,
\quad K=\frac{2I}{I_AU^3},\quad
I_A=\frac{4\pi\epsilon_0 E_0c}{|z_q|},
\]

where `E_0` is the numerical rest energy in eV, as in OPALX `PartData`.
This matches the independent KV envelope/perveance normalization used by the
TPS regression oracle. The initial parser MATCH remains uncoupled transverse;
the tracking tensor can rotate a sampled spatial ellipse without discarding its
finite-sample x/y correlation. Equal macro weights and fixed current are assumed.

Reconstructing full physical E/B and pushing longitudinal `v_perp cross B` forces
would introduce dynamics outside the matched 4D model. A discarded exploratory
physical-E/B run confirmed substantial longitudinal/dispersion evolution; it is
not counted as validation of this implementation. Paraxial transverse work can
produce small kinetic-energy changes; no longitudinal equilibrium is claimed.
This distinction is also visible in the primary
[Xfields transverse-kick implementation](https://raw.githubusercontent.com/xsuite/xfields/main/xfields/beam_elements/spacecharge_src/spacechargebigaussian.h),
where reference-velocity transverse kicks and optional longitudinal kicks are separate.
No Xfields code is copied.

There is no Poisson mesh solve, deposition or migration in this backend. Kokkos
kernels sample particles and apply fields; setup/factorization is on the host.
Global moments use the existing MPI reduction path, including empty ranks.
GPU hardware has not been tested locally.

## Hard-edge geometry and integration

Two prerequisites were exposed by the full native DBA workflow:

1. Independent transforms of adjacent half-open quadrupole/drift boundaries can
   both include one point by a few ulps. The strict guard now recognizes only
   an aligned conventional exit/entrance pair within `64*epsilon*max(1,|r_lab|)`.
   This guard-only numerical seam rule does not change field selection/summation.
   Resolved overlaps, nonaligned planes, RF and multiple contributors remain rejected.
   New tests include transformed roundoff joins and resolved overlap rejection.
2. Unbounded default bend apertures let distant arms claim some shadow rays.
   The new KV example uses explicit 50 mm half-apertures. An ideal hard-edge
   SBEND (`HGAP=0`) can now use an independent explicit `APERTURE`. `HAPERT`
   alone still requires a positive gap; positive-gap chamber limits and RBEND
   behavior are unchanged. Numerical fields of the ideal bend are unchanged.

Ordinary fixed Boris steps smear hard-edge crossings across the small transverse
population. The existing synchronized all-particle boundary controller is therefore
used for **stateless analytic KV**, with density recomputed for each uncommitted
trial. PIC/FFT2D5 eligibility remains unchanged. No experimental particle stride,
new launch pattern, altered test timeout, or relaxed optics acceptance is used.
The Poisson-backend solve counter correctly stays zero for this analytic model.
The controller is costly for large particle populations, hence 256 particles in
the standalone smoke examples. Sampling convergence is measured independently.

## Tests

Final complete run: **195/195 CTest targets passed**, including **18 two-rank targets**,
in **73.40 s**. No CTest target was skipped. Seven pre-existing conditional GTest
cases skipped; no new regression skipped. Full-log inventory is in
`unit-summary.json` and `ctest-final-detail.log` (successful JUnit stdout is truncated).

- Native C++ six-cell COF/MATCH command fixture: success, folded phases, typed MPI
  broadcast, historical lattice/species ownership, failed reruns and iteration limit.
- KV shell, uniform spatial radial density, full reference momentum, section/common-time
  covariance, capacity failure without partial samples, independent default MPI streams.
- Force normalization against the independent coasting perveance, rotated frames,
  empty ranks, frame restoration, zero/invalid current and unsupported spin.
- Hard-edge aperture policy and strict numerical-seam/real-overlap distinction.
- All existing TPS, Gaussian, analytic 3D, Strang, eigenanalysis and other unit tests.

Release/OpenMP Clang 21.1.8 build has no compiler warnings. Focused TPS/optics Doxygen
has no warnings. Clang-format dry-run/Werror and `git diff --check` pass.
No existing matching tolerance, finite-difference policy or test timeout changed.
The new periodic-frame guard checks axis vector differences against 1e-12, matching
the frame accuracy contract; a dot-product threshold would lose angular resolution.

## Statistical sampler convergence (C++ fixtures)

These numbers come from sampler fixtures, **not** from COF/MATCH input runs.
Each point is RMS over four seeds, without finite-sample whitening, using the
same diagonally scaled 4D Frobenius error divided by two as the outer diagnostics.

| Particles | One rank | Two ranks |
|---:|---:|---:|
| 256 | 0.0977075 | 0.137413 |
| 4096 | 0.0261817 | 0.0262458 |
| 65536 | 0.00625106 | 0.00932107 |

Across the factor-256 population increase, errors decrease by factors 15.63 and
14.74, consistent with `N^-1/2`. The shell and radial-density tests separately
check the KV shape; matching a covariance alone would not establish that shape.

## Native DBA input results

These results come from **actual OPALX input runs**, each executing COF, KV MATCH,
KV sampling and one native directed turn. They are distinct from the C++ numerical
fixtures above. All six current/rank cases preserved **256 unique particles**,
the full signed input charge and completed turn 1, with **no losses**. COF and
MATCH JSON are byte-identical between one/two ranks at each current. Particle
samples intentionally use independent rank streams, so their finite-sample
moments need not agree between rank counts.

Emittances below are normalized RMS plane values in micrometres, without pi;
population targets are 2 and 7. Initial/final errors are the scaled 4D covariance
Frobenius norm divided by two, relative to the matched population. The last column
compares final emittances with the actual drawn initial sample, whose covariance
is printed to six significant digits.

| Current [A] | Ranks | Survivors | Initial covariance error | Final covariance error | Final eps_x [um] | Final eps_y [um] | Largest emittance change from initial [%] |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 256 | 0.077783 | 0.064554 | 1.987908 | 6.973745 | 0.001023 |
| 0 | 2 | 256 | 0.11727 | 0.15245 | 1.845444 | 7.470279 | 0.001334 |
| 100 | 1 | 256 | 0.077719 | 0.064382 | 1.987907 | 6.973731 | 0.0009693 |
| 100 | 2 | 256 | 0.11708 | 0.15466 | 1.845351 | 7.470211 | 0.003616 |
| 1000 | 1 | 256 | 0.077045 | 0.061136 | 1.987993 | 6.973658 | 0.005354 |
| 1000 | 2 | 256 | 0.11553 | 0.16288 | 1.844298 | 7.469611 | 0.06076 |

The largest relative emittance change from the drawn sample is **0.06076%**.
Differences from the population targets primarily reflect finite sampling, not the
outer matching residual. This low-particle smoke scan alone is not a statistical
convergence study; the separate four-seed sampler study above supplies that check.

### Time-step refinement

At 1000 A, one rank and NS=16, halving the nominal native step from 12.5 ps to 6.25 ps
retained all particles and the same initial sample covariance. Final covariance
changed by **0.000092567** in the target-scaled metric. Relative final emittance
changes were **-0.0000036034** and **-9.6925e-9**.
This measures particle integration, independently of NS and sampling error.
The unchanged all-particle hard-edge controller adds many substeps; it does not
turn the global nominal step into a collective PIC step-size control.

### Input-level NS refinement

The table below comes from COF/MATCH input runs at 1000 A. Independent continuous
KV reference tunes are 0.6637920064424928 and 1.651228326093787 for the known six-cell
DBA branch. For comparison with the **folded** one-turn eigenphases exported by
MATCH, the corresponding reference phases are 1-Qx and 2-Qy. This uses known DBA
branch information; a general one-turn matrix cannot determine integer winding.
The reference is the independent RK4 envelope/particle-map oracle in
`unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp`, not a native spectral tune measurement.

| NS | Iterations | Fresh matching residual | x eigenphase | y eigenphase | x phase error | y phase error |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 24 | 4.9968e-9 | 0.336371452462 | 0.348728977693 | 0.00016346 | 0.000042696 |
| 4 | 24 | 4.9840e-9 | 0.336248795522 | 0.348761011253 | 0.000040802 | 0.000010663 |
| 8 | 24 | 5.0452e-9 | 0.336218190124 | 0.348769008986 | 0.000010197 | 0.0000026649 |
| 16 | 24 | 5.1594e-9 | 0.336210542538 | 0.348771007730 | 0.0000025490 | 6.6618e-7 |
| 32 | 24 | 5.4572e-9 | 0.336208630910 | 0.348771507375 | 6.3735e-7 | 1.6653e-7 |

Successive phase-error refinement ratios range from
**3.99933 to 4.00615**, confirming the expected second order.
NS=32 phase errors are 6.3735e-7 and1.6653e-7.
No acceptance threshold was relaxed.

### One-turn histograms and density L2

![Native DBA one-turn KV marginals](dba-one-turn-histograms.png)

The figure uses the 1000 A, one-rank OPALX run with 256 particles. Coordinates are
projected to the field-free return section, centered on the finite sample mean
and scaled by the matched population RMS widths. The solid curve is the KV
semicircle marginal, f(u)=sqrt(4-u^2)/(2*pi) on |u|<=2. With 20 bins of width 0.25
over [-2.5,2.5], density L2 errors against **exact bin-averaged** population values
are **0.075874** and **0.13228**. These histogram errors also contain finite-sample
noise; they are not the periodic covariance residual.

![Statistical convergence of KV population moments](sampling-convergence.png)

PNG and vector PDF figures, CSV data and reproducible Node/Gnuplot scripts are
retained beside this report. General 3D HDF5 frame reconstruction is not claimed:
existing TaitBryantAngles output is unwritten, so analysis uses this verified
planar DBA frame and a straight tangent intersection in its field-free section.

## Reproduction and evidence

Run example inputs from their own directory with the standard launcher, e.g.

```sh
OMP_NUM_THREADS=2 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input 1000a.in --info 4
```

Use `-n 2` for the MPI case. `cof-match.in` runs only COF/MATCH; `zero-current.in`,
`100a.in` and `1000a.in` run native one-turn tracking. The source example directory
has no scripts or generated outputs. All scripts, logs, JSON/HDF5, test inventory,
source hashes, reviewed diff and figures are retained in this evidence directory.
Source commit `27a4f6d1a862d4d6ba4c33644d54262aeed897b6` is pushed. External example/evidence files remain in their respective local repositories; they are not included in this source commit.
