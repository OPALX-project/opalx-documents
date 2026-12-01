# Radial matching: deferred command discussion

User proposes an explicit `MATCHRADIAL` attribute. Naming, syntax and implementation
are deferred; no command attribute or solver change is made by this baseline.

The old matched calculation is radial–longitudinal coupled matching, with the
vertical pair treated separately. It needs the self-consistent periodic covariance
iteration, a longitudinal/action constraint, periodic boundary/frame/gauge
identification and a full matched-covariance result/sampler handoff. The current
host 6D tensors/kicks/Strang transport/modes/Williamson normalization are building
blocks; the transverse zero-current MATCH command does not supply that solution.

Coordinate conventions must be explicit:

| Meaning | Legacy cyclotron global notation | OPALX orbit-local notation |
|---|---|---|
| Horizontal transverse / radial-like | x | x |
| Vertical | z | y |
| Longitudinal | y | z |

OPALX laboratory x/z is the ring plane and laboratory y is vertical. Local x is
normal to the orbit tangent and need not equal the cylindrical radial direction
on a scalloped orbit. Local z is along the reference momentum. A physical
right-handed frame conversion can carry signs as well as a permutation. Apply
it to both positions and momenta, and transport covariance/maps as
`Sigma_new=P Sigma_old P^T`, `M_new=P M_old P^-1`, with explicit momentum-unit
and canonical-gauge conversions where required.

Do not blindly swap the legacy internal covariance pairs: `SigmaGenerator`
already uses `(x,px,z,pz,l,delta)` with vertical at indices 2/3 and longitudinal
at 4/5. These pair meanings already correspond to OPALX's abstract interleaved
local order. Legacy `generateMatchedGauss` explicitly swaps its vertical and
longitudinal outputs when filling the old globally named distribution arrays,
and multiplies old momenta by beta*gamma. Treat raw old particle coordinates,
SigmaGenerator's internal covariance and OPALX mechanical/canonical coordinates
as distinct interfaces, preventing a double swap or normalization error.

Read-only source inspected from the previously pinned complete legacy revision
7c0e7a1520fe7bc2bd33ecacd9922fbd94626a26:
`/tmp/opalx-matched-audit/legacy/src/Distribution/SigmaGenerator.cpp` (variables
0..5 at lines105–110 and axis comments), `SigmaGenerator.h::reduce`, and
`/tmp/opalx-matched-audit/legacy/Distribution-complete.cpp::generateMatchedGauss`.
The earlier audit is at
`/Users/adelmann/git/opalx-documents/prs/693/tps-docs/matched-distribution-audit.md`. No legacy solver/Boost/FTps code is restored.
