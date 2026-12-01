# 6D coordinate conversions and TPS space-charge kicks

Status: implemented, validated and **committed/pushed** as `72eabc58fac372fa3fb976963df39c31989361dc`. Remote head verified; working tree clean. Issue #694 updated and read back, remains OPEN. Checkout `/Users/adelmann/git/opalx-match`; branch `694-add-named-match-command-part1`; base `bff2b3632169f566351ec1b3382b5bb97f28be6c`.

## Implemented

`Algorithms/SpaceChargeMap.h/.cpp` provides value-owned `SpaceChargeCoordinates` and `makeSpaceChargeKick`:

- Explicit 6D tangent maps and analytic inverses between existing `(x,xprime,y,yprime,zeta,delta)` section coordinates, common-time mechanical `(rx,ux,ry,uy,rz,uz)`, and local symmetric-gauge canonical coordinates. Common-time axes are the stored section axes, including at a tilted return.
- Section arrival convention `zeta=-beta*c*(t-t0)`; common-time position `r=(x,y,0)+n*zeta` and momentum `du=du_section+g*zeta`, with `g=(chargeE*c/massEV)*(E/(beta*c)+n cross B)`. Both external fields are supplied in lab axes and rotated explicitly. Transverse reference slopes and longitudinal energy coupling are retained.
- Canonical momentum `pi=du+(chargeE*c/(2*massEV))*(B cross r)`, including all three external B components. The transverse subblock agrees with the existing MATCH canonical transform.
- SPD covariance conversion using TPS/Kokkos matrix products and equilibrated LAPACK Cholesky validation; full covariance is converted before extracting the density block.
- A single-reference quasistatic boost with `D=I+(gamma-1)*n*n^T`, `C_rest=D*C_lab*D`, and symmetric force gradient `H=D*A_rest*D/gamma`. The thin map holds position fixed and applies `du += h*chargeE/(beta*massEV)*H*r`. Units: h [m], rest energy [eV], charge in elementary-charge units, H [V/m²]. Signed h supports reversal.
- Both uniform-ellipsoid and Gaussian RMS models use the existing analytic tensor evaluator. Diagnostics retain rest covariance, rest tensor/error/work information, force gradient and propagated quadrature error estimates.
- Shared section-chart construction preserves exact compatibility with existing segment-map metadata and compensated reference values. Generic named/unit-bearing TPS chart parameters now encode common-time species rest energy and canonical kappa*B gauge components; incompatible gauges/species cannot silently compose. Existing charts default to an empty parameter list.
- Doxygen equations, assumptions and numerical limits are included in the focused TPS/optics documentation. The analytic tensor header is installed alongside its required subdirectory for the new installed adapter header; generated install rule checked.

## Numerical review decisions

Nearly tangent slope derivatives use sums of squares instead of cancellation-prone `1-n_x²`/`1-n_y²`. Require `n_s>1e-12`, matching the existing TPS metadata frame accuracy, rather than silently clipping/reversing a section. The cutoff applies only to this new adapter; existing tracker/map tolerances are unchanged.

Final kick coefficients are scaled logarithmically so a large h/beta or small field does not overflow/underflow an intermediate when the final coefficient is representable. Nonrepresentable final coefficients fail explicitly. H is evaluated with a stable matrix force boost, avoiding cancellation between large E and v×B contributions; the existing LorentzBoost is the independent test oracle.

## Validation

- Full Release/OpenMP build, Clang 21.1.8: PASS; zero compiler warnings.
- **182/182 CTest entries PASS**, including **13 multi-rank entries**, **72.00 s**. Existing launcher unchanged: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`.
- **15 new GTest cases PASS on both one and two ranks**, through `TestSpaceChargeMap` and `TestSpaceChargeMapMPI`.
- `tps.map_context` extended with valid/invalid chart parameters and exact join compatibility checks: PASS, as part of the full suite.
- Focused TPS/optics Doxygen: PASS, **zero warnings**. clang-format dry-run/Werror and git diff --check: PASS.
- All 11 changed/new files match the SHA-256 snapshot captured before the final full suite. No production source edits occurred during that suite.

Independent numerical tests cover nonlinear section-event construction followed by RK4 Lorentz flow to a common time; finite-difference Jacobians and second-order refinement; all chart inverse/covariance round trips; canonical gauge signs/normalization; species/gauge incompatibility; full density/correlation conversion; canonical kick symplecticity and all three covariance symplectic power invariants; existing Lorentz fields plus an SI time-impulse calculation at reference momenta 0.01, 2 and 50; signed charge/path/mass scaling; extreme numerical scales; nearly tangent derivatives; reversibility and ambient truncation 0/1/4/EXACT; composition with an existing external drift including longitudinal slip; exact zero-force identities; invalid inputs and MPI rank agreement.

Analytic matrix checks generally allow 2e-12 scaled error; nonlinear central differences use 2e-9 and refinement ratios 3.9–4.1. Symplectic power invariants allow 2e-11 relative accumulation error. The independent relativistic impulse comparison uses 2e-10 relative impulse plus 1e-16 absolute for field cancellation at higher gamma. These are new regression budgets; existing acceptance tolerances were not relaxed.

## Scope and remaining work

The code supplies tangent coordinate adapters and a single frozen-density first-order TPS kick. It is not yet wired into MATCH command execution or particle tracking. NS/Strang interval transport, periodic matching/6D mode solving and a tracking field-provider adapter remain separate steps. **Overlapping elements remain explicitly deferred.** The subsequent publication request was completed: commit pushed and issue #694 updated with status and test results.

The model uses free-space, single-reference quasistatic fields and Gaussian RMS closure. Quadrature estimates exclude covariance/eigensolver/coordinate roundoff and model error. Highly ill-conditioned covariance transformations can fail numerical SPD validation. GPU hardware validation was not performed; new computation is serialized host TPS algebra. Full installation was not run; generated header install rules were inspected.
