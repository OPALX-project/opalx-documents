# Additional Injector 2 closed-orbit search at 870 keV

No stable closed orbit or accepted MATCH was found. The search adds four planar branches and a reflection-related pair of nonplanar solutions to the four previously known planar branches. All ten solutions have growing transverse modes. Native COF confirms their closure; native MATCH rejects them with its existing acceptance requirements.

This investigation retains the complete asymmetric ZYKL9Z.NAR map, SYM=1, BSCALE=1, 870 keV proton energy, and the 30-degree section. RF and self fields remain disabled. No production code, delivered input, map data, or acceptance tolerance was changed.

## Search near the original launch

The original seed, R=392 mm and Pr=-0.00550008 p/(mc), fails to converge with the unchanged native settings. The solver reports `No admissible residual-reducing Newton trial` after 188 map evaluations. Its final residual remains about 4.94 mm in the radial position and 0.00118 p/(mc) in radial momentum. This is not a closed orbit and supplies no matched covariance.

A focused native scan uses 25 seeds at radii 372, 382, 392, 402, and 412 mm, with radial momenta -0.0115, -0.0085, -0.00550008, -0.0025, and 0.0005 p/(mc). Ten converge to the previously known unstable branch A; fifteen fail to converge or to return within the existing search budget. None passes MATCH.

The broader search uses a 48,461-point planar grid: R=240–540 mm in 1 mm increments and Pr=-0.04–0.04 p/(mc) in 0.0005 increments. A separate initial scan extends the sampled radii to 1,150 mm. Additional local and Cartesian searches concentrate around the original launch and include vertical displacements and momenta.

## Confirmed periodic branches

The table lists the eight planar native COF results at the same 30-degree section. The last numerical column gives the largest eigenvalue magnitude of the transverse return map; a magnitude above one indicates growth.

| Branch | R [mm] | Pr [p/(mc)] | Largest eigenvalue magnitude | MATCH |
|---|---:|---:|---:|---|
| A, previously known | 306.613971 | -0.00224810984 | 12.4922 | rejected |
| B, previously known | 328.972490 | 0.00945182755 | 1197.26 | rejected |
| C, previously known | 287.857051 | -0.01054332207 | 516.554 | rejected |
| D, previously known | 326.834909 | 0.01250324895 | 371.342 | rejected |
| E, newly found | 429.655749 | -0.02872080050 | 431.140 | rejected |
| F, newly found | 345.735500 | -0.02079743735 | 2659.12 | rejected |
| G, newly found | 333.601756 | -0.02006189691 | 411.352 | rejected |
| H, newly found | 440.248096 | -0.03058226239 | 346.146 | rejected |

None of the four new planar branches remains near the original radial momentum. Branch D has an oscillatory vertical pair, but its radial multiplier is approximately -371.34. It therefore cannot provide the two stable modes required by transverse MATCH.

The nonplanar pair has R=301.486582 mm, Pr=-0.00482354349 p/(mc), vertical positions y=+/-19.027430 mm, and corresponding vertical momenta py=+/-0.00462875385 p/(mc). Its growing eigenvalues are approximately -0.0934653 +/- 25.2567784i, with magnitude 25.25695. Both reflected solutions fail MATCH. The search finds the negative-y member from the seed R=372 mm, Pr=-0.02 p/(mc), y=0, py=1e-5 p/(mc); native COF independently verifies its positive-y partner.

## Acceptance and numerical checks

Every reported branch passes native COF with the existing position and momentum closure/correction tolerances, both 1e-10 in their respective units. The baseline retains DOP853, DT=50 ps, FDSTEP={1 micrometre, 1e-7 p/(mc), 1 micrometre, 1e-7 p/(mc)}, MAXIT=30, MAXSTEPS=50,000, and MAXPATH=8 m. Scaling and damping remain unchanged.

Each of the ten solutions is checked in three additional native runs:

- two MPI ranks with the baseline controls;
- DT=25 ps, with the original FDSTEP;
- half the original FDSTEP, with DT=50 ps.

All 30 additional runs converge, remain classified UNSTABLE, and reach the explicit MATCH rejection `MATCH requires two stable, well-conditioned oscillatory modes.` The nonplanar checks preserve all four solved launch coordinates. No matched output is produced. The largest closure residual across these checks is 8.57e-11 in the coordinate units. MPI and timestep changes preserve the growth conclusion.

The small contracting multipliers of the high-growth branches are more sensitive to finite-difference resolution. Their detailed values and reciprocity should not be treated as converged precision optics. This sensitivity does not affect the rejection: the growing multipliers remain far outside the unit circle under both refinements. For example, the largest magnitude on new branch F changes from 2659.12 to 2659.08 when FDSTEP is halved.

## How candidates are found

The diagnostic programs link the unmodified OPALX field-map reader and closed-orbit solver. They use the original closure tolerances, derivative steps, scaling, damping, and iteration limit. Their faster transport approximations supply seeds only. Every reported orbit, eigenvalue classification, and MATCH decision comes from the unchanged native OPALX executable.

The planar grid uses fixed-azimuth RK4 transport and is repeated with 2,160 and 4,320 steps per revolution. This screening method requires forward azimuth and trajectories inside the map's field support. It is not a complete search of the native return map: field-free regions and azimuthal reversals can occur. Separate Cartesian RK4 screening therefore uses the shared OneTurnMap and ray-step services, permits field-free regions, and checks additional planar and off-plane seeds. It omits native support and interpolation-cell event subdivision, so its candidates must be checked with native COF.

The off-plane searches include positive vertical displacements from 0.1 to 30 mm, vertical momenta of either sign, and pure vertical-momentum seeds. Negative-displacement partners follow from simultaneous reflection of vertical position and momentum in this median-plane field model. This part of the search produces the nonplanar pair described above.

The completed diagnostic searches comprise the following attempts. Counts include unsuccessful launches and Newton failures; they are not counts of distinct orbits. The two dense scans repeat the same seed grid at different transport resolutions.

| Search | Seed attempts | Screening transport |
|---|---:|---|
| Initial broad planar search | 552 | azimuth RK4, 2,160 steps |
| Dense planar grid | 48,461 | azimuth RK4, 2,160 steps |
| Same dense grid, finer transport | 48,461 | azimuth RK4, 4,320 steps |
| Local planar and off-plane search | 1,189 | azimuth RK4, 4,320 steps |
| Broad Cartesian and off-plane search | 388 | Cartesian RK4, 50 ps |
| Dense Cartesian search near injection | 1,390 | Cartesian RK4, 50 ps |

The last Cartesian search uses a planar grid R=360–424 mm in 2 mm increments and Pr=-0.02–0.02 p/(mc) in 0.001 increments, the original launch, and 36 pure vertical-momentum seeds. The native checks confirm every distinct screening candidate; the positive-y partner is checked separately.

## Scope of the negative result

This is a finite multistart search, not a proof that no stable orbit exists at 870 keV. A narrow attraction basin, another orbit family, or a higher-period solution could escape these searches. Numerical nonconvergence is recorded as a failure to find an orbit, not as evidence of physical nonexistence.

The result concerns the static, zero-current transverse model used by the current MATCH command, including its existing first-order off-plane magnetic-field extension. The nonplanar solutions have not been validated against a complete three-dimensional field model. The old tutorial's accelerating injection launch includes RF and starts at 868.5 keV. Failure to find a static matched covariance here does not establish that the original accelerating injection is invalid.

Inputs, diagnostic sources, raw search tables, and native logs remain in this directory, outside unit_tests and the delivered rings/match-test examples. The machine-readable summary is [search-summary.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-870kev-orbit-search-20261129/search-summary.json). The original launch's native log is [run.log](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-870kev-orbit-search-20261129/runs/focused-000/run.log).
