# Injector 2 at 870 keV: comparison with OPAL 2022.1

The comparison supports OPALX's rejection of the selected closed orbit for zero-current transverse matching. Old OPAL finds the same orbit and its native particle tracking gives the same growing modes within the accuracy of the comparison. The main discrepancy concerns the radial linearization in the legacy closed-orbit finder. Its printed tune values also require care: they encode hyperbolic growth and do not demonstrate stability.

No production source, delivered example input, field map, or acceptance tolerance was changed. Diagnostic programs, input copies, and outputs are confined to this directory.

## Controlled model

Both runs use 870 keV protons, the complete asymmetric ZYKL9Z.NAR map, unit field scale, no RF, and no space charge. The section lies at 30 degrees. Old OPAL uses `SYMMETRY=1` and explicitly `NSECTORS=1`; OPALX uses one full-annulus `CYCLOTRONSECTOR` with `SYM=1`. No sector averaging or imposed fourfold symmetry enters the comparison.

The original tutorial input differs from this model. It launches at 868.5 keV, RINIT=392 mm and PRINIT=-0.00550008, and enables RF acceleration. Those launch coordinates do not establish a static closed orbit at 870 keV.

## Closed orbit

Native OPAL 2022.1 converges to R=0.306614 m and Pr=-0.00224811 at the 30-degree section, at its printed precision. Suitable radius guesses include 325, 335, 337, 340, and 345 mm. Several other guesses fail. Thus an initial Newton failure does not establish that the orbit is absent.

OPALX gives R=0.306613971020588 m and Pr=-0.002248109835659 in p/(mc). A separate RK4 reconstruction of the Gordon orbit equations, querying the unmodified old OPAL field implementation, gives R=0.306613970999618 m and Pr=-0.002248109846025 with 69,120 steps per turn. The differences are 2.10e-11 m and 1.04e-11 p/(mc). This high-precision comparison uses the diagnostic reconstruction; the native old executable prints only six significant figures for the closed orbit.

The orbit spans radii of approximately 0.29154–0.51469 m. Its large azimuthal variation is retained by both implementations.

## Coordinate conventions

The coordinate transformation is the proper rotation

\[
(x,y,z)_{\mathrm{old}}\longmapsto(x,-z,y)_{\mathrm{OPALX}}.
\]

It applies to positions, momenta, and magnetic-field vectors. Old OPAL's horizontal plane is x–y and its vertical direction is z. OPALX's horizontal plane is x–z and its vertical direction is y. This transformation includes a sign; a plain exchange of y and z would be incorrect.

Positive stored map field produces old Bz=-F and new By=+F, consistently with that rotation. Old RINIT uses millimetres and PHIINIT uses degrees; OPALX section positions use metres and the input section angle uses radians. PRINIT and the current section momenta both use p/(mc). Internally, the old Gordon solver instead scales momentum by a=c/omega0, giving momentum variables with dimensions of length. The diagnostic reconstruction converts them to p/(mc) before comparing matrices.

A coordinate rotation, momentum rescaling, or section change conjugates the return matrix for the same orbit. It therefore cannot explain a change in its eigenvalues.

## Field-map interpolation

The old and new readers preserve the same full-circle field values, bilinear interpolation, recomputed five-point derivative tables, one-sided boundary stencils, and periodic seam column. The old implementation stores kilogauss; the new reader converts to tesla before differentiating. After conversion to SI units, 4,097 common sampling points give these maximum absolute differences:

| Quantity | Maximum difference |
|---|---:|
| F | 5.17e-14 T |
| radial derivative table | 1.17e-13 T/m |
| angular derivative table | 2.09e-12 T/rad |

These differences are roundoff. They do not explain the different radial optics.

The relevant distinction is between two derivatives of the same field data. The old Gordon variational equations use the bilinearly interpolated five-point derivative table. OPALX's finite-difference return map differentiates particle transport through the bilinear field interpolant. In general,

\[
\partial_r\,\mathcal I[F]\ne\mathcal I[D_r F],
\]

where the operator I denotes bilinear interpolation and D_r denotes the five-point stencil. At the launch point, these gradients are 0.24590939 and 0.25545796 T/m, respectively. Along 8,640 orbit samples, their RMS difference is 3.06 T/m and their maximum difference is 19.49 T/m. The sharp radial structure makes this distinction consequential.

The vertical linearization uses the interpolated derivative tables in both implementations, through the first-order off-plane magnetic field. Its eigenvalues consequently agree much more closely.

## Eigenvalues and the legacy tune output

The table gives the growing multiplier in each plane. All entries are real. Each plane also has a reciprocal or approximately reciprocal contracting multiplier.

| Calculation | Radial growing multiplier | Vertical growing multiplier |
|---|---:|---:|
| Legacy Gordon equations, reconstructed with old library fields | -7.702040 | 12.492177 |
| Native old particle tracking, finite-difference return map | -8.512686 | 12.492174 |
| OPALX finite-difference return map | -8.512824 | 12.492177 |

The legacy reconstruction is not a native monodromy-matrix dump. Its equations reproduce the old native tune output and provide the matrix needed to interpret it. Native old particle tracking supplies an independent check of the actual transport linearization.

The complete OPALX eigenvalue pairs are approximately (-8.512823505, -0.117469839) and (12.492176725, 0.080050101). They describe growing modes, so no positive-definite transverse covariance with nonzero emittance can remain periodic under this linear map.

Old OPAL prints radial and vertical tunes of approximately 0.675088 and 0.598117. In `ClosedOrbitFinder::computeTune`, the branch with abs(trace(M)/2)>1 uses a negative acosh term, combines it with a zero-crossing count, and returns a real number. These outputs therefore are not ordinary oscillatory tunes. Reconstructing that convention from the legacy matrices gives 0.675087532 and 0.598117442, consistent with the native output.

The approximately 10.5% difference between the radial growth magnitudes from legacy Gordon optics and OPALX does not originate in the TPS eigensolver. Native old particle tracking approaches the OPALX result when its time step is reduced.

## Verification and limits

Native old orbit/tune runs at 4,320, 8,640, 17,280, and 34,560 steps per turn converge to the same branch. A two-rank run reproduces the printed orbit and tunes. Fresh OPALX runs on one and two ranks give identical section coordinates and eigenvalues. COF succeeds; MATCH rejects both with `MATCH requires two stable, well-conditioned oscillatory modes.`

For native old tracking, eight central perturbation runs reconstruct the four-dimensional return map at each of 20,000, 40,000, and 80,000 steps per design turn: 24 successful runs. The radial growing multipliers are -8.509750, -8.512163, and -8.512686. The comparison uses 10 micrometre position perturbations and 1e-6 p/(mc) momentum perturbations, then cubic interpolation to each particle's section return. Eight-decimal scientific ASCII output and crossings of bilinear grid cells limit the numerical precision; this is agreement at the displayed comparison accuracy, not bitwise matrix equivalence.

Old tracking also rounds its reference tangential momentum through a float radicand and float square-root overload. Here Pt differs from a double evaluation by -2.05e-9 p/(mc). Its reference return error is several tens of nanometres. This small launch difference cannot explain the order-one growth or the legacy radial-linearization discrepancy.

These results concern the selected branch in the static, zero-current model. They do not prove that every possible closed orbit at 870 keV is unstable, nor establish a minimum matching energy. They do not validate accelerating injection or space-charge matching.

## Implication before any code change

The evidence supports retaining the current transport-based finite-difference map and the stable-mode acceptance requirement. Relaxing a tolerance or replacing the OPALX eigenvalues with legacy printed tunes would conceal the instability.

If the interpolation model is reconsidered, it should provide a consistent field and gradient model and be checked against native tracking, orbit closure, and step refinement. That would change the numerical field model and requires a separate discussion. This audit identifies no need to change the current reader, coordinate rotation, or eigensolver.

## Companion material

Machine-readable results and provenance are in [comparison.json](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-old-opal-comparison-20261129/comparison.json). Reproducible C++ and Node diagnostics, build commands, copied inputs, native run logs, and exact legacy source snapshots are stored alongside it. [HANDOFF.md](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-old-opal-comparison-20261129/HANDOFF.md) records the audit state.

The exact old tune convention is in [ClosedOrbitFinder-2022.h](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-old-opal-comparison-20261129/legacy/ClosedOrbitFinder-2022.h:790); its radial variational equations are at line 697. The old field implementation is in [Cyclotron-2022.cpp](/Users/adelmann/git/opalx-documents/prs/693/match-694/injector2-old-opal-comparison-20261129/legacy/Cyclotron-2022.cpp:690). The current finite-difference map construction is in [ClosedOrbitSolver.cpp](/Users/adelmann/git/opalx-match/src/Algorithms/ClosedOrbitSolver.cpp:135).
