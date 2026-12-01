# PSI Injector 2: full-map adaptation and 5 MeV validation

The working example is [injector2-5mev](/Users/adelmann/git/rings/match-test/injector2-5mev). The user's final steering changed the test energy from 868.5 keV to **5 MeV**. COF, MATCH and a native matched-bunch one-turn run pass on one and two MPI ranks. The lower-energy inputs remain separately labelled as an unstable-orbit diagnostic; they are not claimed to be a successful matched-bunch example.

## Results at 5 MeV

| Check | One MPI rank | Two MPI ranks |
|---|---|---|
| COF | Converged, STABLE | Same; byte-identical JSON |
| MATCH | Pass | Same; byte-identical JSON |
| MOMENTS=MATCHED sampling | Pass | Pass |
| Native directed turn 1 | Complete | Complete |
| Particles after one turn | 256 finite, unique IDs | 256 finite, unique IDs |
| Total charge | 9.999999999999978e-13 C | Same |
| Reference return-position error | 6.780935e-9 m | Same |
| Relative reference momentum-magnitude drift | 1.332268e-15 | Same |

Full tunes: **Qx=1.244867786118251**, **Qy=1.516365076205413**. MATCH diagnostics: symplectic residual 3.840895e-9, periodic covariance residual 1.128620e-9, normalization residual 2.768868e-17. Native return time is 1.974933722984559e-7 s; path length is approximately 6.08805 m.

The beam is one instantaneous bunch of protons at 5 MeV kinetic energy, BCHARGE=1e-12 C, with normalized RMS mode emittances {2e-6,7e-6} m, without pi. The distribution uses MOMENTS=MATCHED. Prescribed, initially uncorrelated longitudinal widths are SIGMAZ=1 mm and SIGMAPZ=1e-5 times the reference momentum p/(mc). RF and self fields are off. These are transverse 4D matching and transport checks, not a longitudinal or space-charge equilibrium.

The one-turn validation uses actual OPALX native Boris particle transport with TRACK_DT=10 ps. No standalone ray driver substitutes for OPALX. Final HDF5 is at common time in the moving bunch frame; it must not be subtracted directly from fixed-section MATCH covariance to claim moment preservation. No finite-sample statistical-convergence claim is made here.

## Original map and coordinate conventions

The source is the old [Injector2.in](/Users/adelmann/git/opal-manual/sections/tutorial/examples/Injector2.in), using [ZYKL9Z.NAR](/Users/adelmann/git/opal-manual/sections/tutorial/examples/Fieldmaps/ZYKL9Z.NAR). The magnetic map is copied byte-for-byte to [fieldmap/injector2-ZYKL9Z.NAR](/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR).

SHA-256: `b57d553a528b24b2584944a9003ca5a8c5d946b56b11171aad24791d9dba19f7`.

There are 179 radial samples, from 0.239 to 3.799 m at 20 mm spacing, and 1080 angular samples at 1/3 degree over the full 360 degrees. The map is not fourfold symmetric, particularly at low energy: a 90-degree rotation changes some samples by up to 1.02554226 T. Neither energy case folds, averages or repeats a reduced sector. Both use **SYM=1, BSCALE=1 and the complete original map**, including any remaining asymmetry at 5 MeV. Wrapping 360 degrees to zero is coordinate periodicity, not a 90- or 180-degree symmetry assumption.

The proper old-to-new rotation is (x,y,z)_old -> (x,-z,y)_OPALX. Laboratory x/z is horizontal and y vertical. Positions are metres; mechanical momenta are normalized by mc. The section remains at azimuth 30 degrees, with a tangential forward direction. At 5 MeV, the section-origin radius is 0.865 m; native COF finds an offset of approximately -0.000430913 m and radial momentum -0.02382479757 p/(mc).

The sector's nominal placement radius is the map midpoint, 2.019 m. Setting its X to 2.019 minus the section-origin radius and the enclosing RING X to the section-origin radius keeps the physical map centre at laboratory zero. Changing this bookkeeping radius does not scale or move the physical map. BEAM ENERGY is total GeV, PMASS+5/1000. The old accelerating model's RF, extraction hardware and probes are omitted for static matching. The +/-50 mm vertical field-support bounds are not a validated chamber aperture. The existing first-order off-plane extension of the median-plane map is unchanged.

An auxiliary planar polar-RK4 shooting calculation suggested an orbit seed; **all reported COF, eigenanalysis, MATCH and particle-transport results were then computed by OPALX**. Seed-search data are retained in polar-seeds-5mev.json for provenance.

## Numerical consistency

Final COF defaults: DOP853, DT=50 ps, FDSTEP={4e-6,4e-7,4e-6,4e-7} in (m,p/(mc),m,p/(mc)). The unchanged MATCH limits are eigenvalue modulus band 1e-8 and symplectic/periodic residual limits 1e-7.

| Independent refinement | Max eigenvalue modulus error | Relative scaled covariance change | Max full-tune change |
|---|---:|---:|---:|
| COF DT/2 | 2.444658e-10 | 3.488177e-10 | 1.534195e-10 |
| FDSTEP/2 | 3.092560e-9 | 5.749358e-9 | 5.449645e-10 |

Both refinements pass MATCH. Covariance changes use the Frobenius norm after dividing entry ij by the product of the COF coordinate scales si*sj. Full tunes are compared by horizontal/radial and vertical labels, not sorted fractional phase.

An initial 1 micrometre position FDSTEP passed at DT=50 ps but gave eigenvalue modulus error 1.024185e-8 at DT=25 ps, marginally beyond 1e-8. The final 4 micrometre steps reduce differentiation sensitivity and pass both independent refinements. No tolerance relaxation, field adjustment or map projection was introduced. Initial and exploratory runs, including the rejection, are preserved under runs/5mev-fd1-* and runs/5mev-fd*.

## Full-circle source support and tests

Uncommitted changes are in [opalx-match](/Users/adelmann/git/opalx-match); the patch is [full-annulus.patch](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-20261129/full-annulus.patch).

- Existing CYCLOTRONSECTOR accepts SYM=1 when the map spans 360 degrees. Map-span validation still rejects incompatible symmetry values.
- Host containment, interpolation-cell lookup, the native Kokkos field kernel and device descriptor wrap negative atan2 angles only for the full annulus. Partial sectors retain their signed-angle, half-open support.
- Tiny negative angles that round to 2*pi after wrapping select column zero, keeping the seam supported.
- Spatial candidate selection already conservatively retains full-circle geometry; this is now documented.
- Synthetic C++ regression tests use distinct quadrant values and exercise both angular seams, interpolation cells, radial/vertical bounds, host/device/descriptor agreement and conservative spatial candidates. No input files run inside unit_tests.

Release/OpenMP build with Clang 21.1.8 succeeds without compiler warnings. **191/191 CTest targets pass, including 16 multi-rank targets**, in 96.54 s. The targeted cyclotron tests also pass independently. clang-format dry-run with Werror and git diff --check pass. API Doxygen generation succeeds; its 314 warnings refer to untouched/general code, with none for the modified CyclotronSector or DeviceExternalField files. No dependency edits, commits or pushes were made.

## Retained 868.5 keV diagnostic

[injector2-868p5kev](/Users/adelmann/git/rings/match-test/injector2-868p5kev) preserves the earlier attempt. The old injection launch did not converge directly to a periodic orbit. Other seeds produced periodic branches, all unstable in the native checks performed. The supplied branch has multipliers approximately {-8.68440147,-0.11514898,12.47041237,0.08018981}. DT/2 and FDSTEP/2 confirm that result.

At that energy, COF and separate zero-emittance reference tracking pass on one/two ranks. MATCH correctly rejects the selected branch with “MATCH requires two stable, well-conditioned oscillatory modes”; consequently its matched-bunch one-turn input stops at MATCH. The explicit one-turn-reference.in diagnostic is not a matched finite-emittance bunch. These checks do not prove that no stable injection-energy branch exists anywhere. Further low-energy investigation was superseded by the user's instruction to run 5 MeV.

## Reproduction and files

Run from the example folder; use -n 2 for the MPI check:

```sh
cd /Users/adelmann/git/rings/match-test/injector2-5mev
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-match.in --info 4
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input one-turn.in --info 2
```

Validation used copies under this note's runs/np1 and runs/np2 directories, so logs, JSON, HDF5 and OPALX-generated visualization files stay outside the delivered input tree. All original four examples and their map are unchanged by hash comparison. The package contains 26 .in files and two magnetic maps; no scripts. Detailed metrics, input hashes and executable provenance are in [validation.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-20261129/validation.json).

Follow-up: committed as e7d1fe5d4 (not pushed), using the existing Physics::pi/two_pi constants. All six focused cyclotron tests, including MPI, passed again after this cleanup. The 5 MeV COF JSON is byte-identical when rerun with the updated binary. An energy-descent study to 870 keV is recorded separately in ../injector2-energy-descent-20261129/.

Energy-descent result: the subsequent [5 MeV to 870 keV study](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-energy-descent-20261129/RESULTS.md) confirms MATCH at 1.3583984375 MeV, but finds no valid MATCH on four checked 870 keV periodic branches. Full source support is committed as e7d1fe5d4, not pushed.
