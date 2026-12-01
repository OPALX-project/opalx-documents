# Sector-seam ownership: cause and proposed correction

Investigation only. No OPALX source, guard, field map, lattice input, matching
acceptance tolerance or unit test was changed. Overlapping-element support and
MATCHRADIAL remain deferred. Checkout is clean at d5d49543bf8fcf392395543997d4173050b4dab3.

## Exact cause

CyclotronSector::isInside computes local `theta=atan2(z,x+Rm)` and applies the
half-open angular test `0 <= theta < 2*pi/SYM`. isInsideBody delegates to it.
The scalar/device field helper independently repeats the same angular test.
For a sector's single local chart this convention is sensible. It is not a
consistent partition when adjacent sectors each derive their own chart from
independently rounded translations, quaternion rotations and nominal radius.

Actual parsed/placed PSI geometry at laboratory (2.1315016372589941,0,0) gives:

| Quantity | SM0 | SM7 |
|---|---:|---:|
| Local theta [rad] | 0 | 0.7853981633974482 |
| Excluded exit angle [rad] | 0.7853981633974483 | 0.7853981633974483 |
| theta minus exit | -pi/4 | -1.1102230246251565e-16 |
| Selected by isInside | yes | yes |
| Returned vertical field [T] | 1.4711128630034123 | 1.4711128630034118 |

SM0 includes its entrance. SM7's angle is one representable double below its
exit, so its strict comparison also includes the point. The guard is correct
to reject these two contributors; relaxing it would permit approximately
2.942225726006824 T instead of one approximately 1.4711 T contribution at this
sample. Both support and nominal-body sets contain two distinct sectors, so
this is not a duplicate map handle, MPI duplication, or a false guard count.

The stored geometry is not exactly one common ring either. The field-grid
formula for nominal radius evaluates to 3.3000000000000003 m in this build,
whereas input positions use the rounded literal 3.3. After pose composition,
reconstructed sector centres differ from intended centre (0,0,0) by up to
2.220446049250313e-15 m. SM7's reconstructed centre is
(-1.7763568394002505e-15,0,-1.3322676295501878e-15) m. These radius/placement
roundoffs and local angular evaluation combine to put the same world point
inside both stored wedges. atan2 itself is not an incorrect function.

Source locations:
- src/AbsBeamline/CyclotronSector.cpp:19,38–42 (radius, host containment).
- src/AbsBeamline/CyclotronSector.h:59–77,120–122 (field predicate and body).
- src/Elements/PlacementResolver.cpp::resolveExplicitPoses (pose composition).
- src/Algorithms/ExternalFieldRayTracker.cpp:155–169 (strict contributor guard).

## Generality checks

A read-only C++ probe parsed the actual input, used the production placement
resolver and field selection, and inspected all 8 seams at 5 radii between 1.91
and 4.69 m with 11 near-boundary offsets per seam/radius. Among 440 queries,
388 had one owner, 42 had two and 10 had none. These are sampled floating-point
queries, not 440 distinct physical regions. Some sub-ulp offsets produce the
same represented point. The ambiguity can create both tiny gaps and tiny
overlaps; special-casing the SM7/SM0 wrap is insufficient.

At the original launch, offsets z=-1e-12,0,+1e-12 m select respectively SM7,
SM0+SM7,SM0. Starting at the interior section avoids the initial seam but the
strict guard still rejects a later sector crossing. Moving the observation
section is useful for diagnostics but does not fix ownership.

The existing test EightRotatedSectorsOwnEverySeamExactlyOnce synthesizes local
points using angle subtraction and a simple radius. It does not pass world
points through the actual PSI translations, parent frame and quaternion pose
chain. Its exact-seam checks therefore miss this example.

## Why a local epsilon is not the recommended fix

A diagnostic prototype snapped each element's local angle independently to 0 or
its exit within 64*double-epsilon. Near the edges of that snap band, 1056 queries
still gave 13 unowned and 33 doubly owned points. The transition moved; the
independent charts were not made consistent. This was a diagnostic experiment,
not a production tolerance choice or an implemented patch.

Similarly, shrinking every exit creates gaps, widening both boundaries creates
more overlaps, replacing `<` with `<=` is incorrect, and accepting whichever
sector appears first depends on container/name ordering. Exempting cyclotron
sectors from the SC guard could hide real overlapping magnets and leave field
double counting untouched. Hardcoding a radius or changing compiler FMA settings
would at best mask one example.

## Proposed sector-only correction

1. During placement/preparation, recognize and validate a tiled cyclotron sector
   family from the same ring. Require compatible annular/vertical bounds, plane
   orientation, symmetry/span, common centre and physical entrance/exit geometry,
   with unique sector slots. Logical adjacency can be a hint, not proof of
   geometric adjacency. Register only intended seams whose discrepancies fit a
   documented transform-roundoff budget. Do not use a broad physics/geometry
   acceptance tolerance to merge finite gaps or overlaps. If compatibility is
   ambiguous, do not force a tiled interpretation.
2. Give the validated family ONE common ring frame and angular partition. For
   each original world point, make one sector-index/shared-boundary decision in
   that frame, before independent element-local transformations. At a shared
   seam, the incoming sector owns the point and the outgoing sector does not;
   the final seam wraps to sector 0. A family-wide owner decision prevents two
   elements from independently accepting or rejecting the same boundary.
   Retain the original radial/vertical extent checks. Interpolation coordinates
   near an accepted boundary must remain within the valid grid, with only
   explicitly bounded roundoff correction; field values, derivatives, scaling
   and trim-coil formulas are unchanged.
3. Use the same ownership metadata/helper in OpalBeamline support/body queries,
   scalar field addition, native particle field paths and device descriptors.
   A guard-only selection fix is insufficient if the field kernel later repeats
   the inconsistent local angular test. Evaluate ownership from the original
   world point, not a local-to-world round trip. Include both mapped and fallback
   native field paths in the implementation audit.
4. Leave the strict SC guard unchanged. Multiple independent families, another
   magnet overlapping a family, duplicate sector slots, finite angular overlap,
   noncoaxial sectors or incompatible geometry must not be silently reduced to
   one contributor. Ordinary native field summation remains available for
   untiled layouts; analytic SC continues to reject actual/unsupported overlap.
   This is a consistent representation of adjacent hard-edge sectors, not an
   overlapping-element Strang scheduler or a field-superposition policy change.

The topology/geometry registration and its roundoff budget require care in the
implementation. The proposal is deliberately broader than adjusting one
floating-point comparison, but stays confined to validated sector seams.

## Regression and validation required for a fix

- C++ fixtures with the PSI numerical poses, Rm/grid values and enclosing ring
  transform, without running input files in unit_tests. Check all seams/radii,
  exact and signed-zero boundaries, nextafter/ulp offsets and offsets beyond
  the roundoff band; exactly one owner and one field contribution.
- Translated/rotated ring families, wrap-around, differing symmetry including
  the half-ring case, and ordering/name independence.
- Host/body/scalar/device field agreement, including native mapped and fallback
  paths, plus no field doubling or holes when rays cross the seam in either
  direction. Preserve off-plane field and trim-coil behavior.
- Negative fixtures with duplicate sectors, deliberately shifted/rotated or
  noncoaxial sectors, incompatible extents and a genuinely overlapping magnet.
  Incompatible tilings must not acquire a unique-owner exemption; the strict
  analytic-SC guard must still reject multiple contributors.
- One/two-rank tests and the native 72 MeV guard and TPS/native baseline, followed
  by all unit tests and backend CI. Reassess DT/FD/map diagnostics afterward;
  this seam defect has not been proven the sole cause of their error floors.

## Evidence and reproducibility

seam_probe.cpp/build_probe.py use the existing OPALX compiler/link configuration
and CTest MPI launcher. They are external investigation tools, not replacements
for the native OPALX baseline. Outputs: geometry.json (full-precision and hex
angles, poses, centres, fields), seam-scan.csv, epsilon-scan.csv, angles.csv and
summary.json. analyze_probe.py checks and summarizes the saved measurements.
Existing relevant CTest output is in existing-tests.log. No full suite is claimed
for an unimplemented fix. No code was committed or pushed.
