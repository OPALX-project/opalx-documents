# Issue 551: R34 discrepancy resolved by matching the output section

The reported R34 discrepancy is an endpoint and coordinate-frame mismatch,
not evidence of a difference in the bend field. No production source, field
model, FINT convention, archived result, or numerical baseline was changed.

## Evidence and provenance

The supplied `/Users/adelmann/Downloads/opalx-551-reproduction.zip` was extracted
unchanged into `opalx-551-reproduction/`. Every file listed in SHA256SUMS passes.
Rerunning `compare.py` and `analytic/analytic_edge.py` produces byte-identical
saved output. The new investigation imports the supplied tracker's field and
Lorentz RHS unchanged and changes only endpoint selection and output encoding.
Only arc mode is investigated; no conclusion about a replacement field model
or the physical validity of arc versus pole-face-normal geometry follows.

The archived OPALX executable revision is
`c20fbbdce74d4b1c92f8ad32f1955a7950d47f17`. Its OrbitThreader,
LinearTransferMapBuilder, SBend, BendFieldModel and Geometry sources were
compared with the current checkout using `git diff c20fbbdce -- ...` and are
unchanged. Existing unrelated working-tree modifications were left alone.

## Different reference endpoints

The bundle's tracker launches at z = -1 m in entrance-face coordinates and
stops each ray on a fixed plane 1 m behind the nominal exit face. Slopes use
the nominal exit tangent as their longitudinal direction.

OPALX instead stops the reference when its accumulated path reaches
`ZSTOP = 3.0471975511965974 m` (OrbitThreader.cpp:409-417). Its stored frame
is transported with the actual reference momentum (recordReferenceSample,
OrbitThreader.cpp:634 onwards). Shadow rays stop at the plane through that
reference endpoint, perpendicular to its momentum
(LinearTransferMapBuilder::trackRayToExit). Slopes are momentum projections
onto that frame divided by the frame's longitudinal momentum component
(LinearTransferMapBuilder.cpp:279-297).

Crucially, the Python correction stops ONLY THE REFERENCE at nominal accumulated
path; shadow rays still stop on a COMMON PLANE. Stopping every shadow at equal
individual path would define another map.

The independent reference trajectories give:

| Case family | Path to fixed design plane [m] | Extra path to OPALX endpoint [m] |
|---|---:|---:|
| A, full gap 0.2 m | 3.045007104992 | 0.002190446204 |
| B, full gap 0.02 m | 3.047174479981 | 0.000023071216 |

FINT does not affect the midplane reference in these cases. The archived A-fint0
OPALX log independently reports an unowned final interval from path 3.045007
to 3.047198 m, after the downstream drift body. The reference is already outside
the fringe support there. In A the actual outgoing slope relative to the nominal
tangent is approximately 0.001016, so the two output frames also differ slightly.

## Controlled comparisons

All numbers below apply the bundle's same algebraic drift subtraction,
`D(-1) M D(-1)`. Python uses the supplied DOP853 settings, central differences
of 1e-5, and maximum path step full_gap/20.

| Case | Saved OPALX R34 [m] | Original Python [m] | Matched Python [m] | Matched minus OPALX [m] |
|---|---:|---:|---:|---:|
| A-fint0 | 1.047079465998 | 1.044876474715 | 1.047079465990 | -8.44e-12 |
| A-fint0p1 | 1.046991068882 | 1.044782357795 | 1.046991068891 | +9.24e-12 |
| B-fint0 | 1.047196902694 | 1.047173819764 | 1.047196902684 | -9.55e-12 |
| B-fint0p5 | 1.047196467977 | 1.047173354849 | 1.047196467968 | -9.61e-12 |

For A-fint0, controlled intermediate results are:

| Change from original tracker | R34 [m] |
|---|---:|
| Output frame only, at original reference location | 1.044876993807 |
| Output location only, retaining nominal frame | 1.047078946898 |
| Both output location and reference frame | 1.047079465990 |

Endpoint matching removes the millimetre-scale error; the frame removes the
remaining approximately 0.519 micrometre in the endpoint-only comparison.

## Independent drift/frame identity

Let V be the raw vertical block at the fixed design plane, delta_l the extra
field-free path, and c the cosine between reference and nominal exit tangents.
At first order, the matched block is

    V_matched = D(delta_l) diag(1, c) V.

The frame change leaves y unchanged and multiplies y' by c. The subsequent
drift has physical length delta_l along the actual reference. This predicts the
directly integrated matched vertical blocks to maximum absolute entry errors
of 1.30e-13 for A and 1.78e-15 for B. This is independent confirmation of the
endpoint explanation, rather than merely a fitted correction to R34.

## What drift removal does and does not do

The original discrepancy exists BEFORE drift subtraction. For A-fint0, raw R34
is 3.065348855428 m in the original Python calculation and 3.067573286408 m
in OPALX, a difference of 2.224431 mm. With endpoint and frame matched, raw
R34 agrees to about 4.5e-10 m at default numerical settings.

Both programs apply the same invertible D(-1) M D(-1), so subtraction is not
the cause. It does mix differences in R33/R43/R44 into the displayed R34:

    R34_removed = R34_raw - Ld*R33_raw - Ld*R44_raw + Ld^2*R43_raw.

Here Ld = 1 m. This explains why the raw and drift-subtracted discrepancies
are not identical, and why the default matched raw R34 residual can be larger
than the drift-subtracted one.

The bundle's description of these matrices as maps "between nominal faces"
needs qualification. A nominal drift's region can contain fringe field, and
the OPALX endpoint is beyond the fixed design plane. Removing two ideal 1 m
drift matrices does not move the physical observation sections onto pole faces
or remove fringe dynamics within the nominal drift regions. For comparisons,
label these as algebraically drift-subtracted maps and specify the actual
entrance/output sections and frames.

## Verification and limits

- Halving both the finite-difference amplitude (to 5e-6) and maximum path step
  (to full_gap/40) changes matched drift-subtracted R34 by at most 7.82e-12 m.
  The largest refined R34 residual against archived OPALX is 2.54e-12 m.
- The other vertical-block entries also close: refined maximum absolute
  residual across cases is 1.66e-9 (entries have their respective units).
- Refined horizontal-block maximum absolute residual is about 5.88e-8.
  This investigation does not claim full 6x6 map equivalence or establish the
  source of these much smaller remaining transverse differences.
- Fresh A-fint0 runs with one and two MPI ranks give identical printed full
  6x6 maps. They used the pre-existing OpenMP executable at revision
  `8467ce03c26a3d39e2b1f53f2f49d600b270c5b7`, NOT a rebuilt pinned revision.
  Its printed full map differs from the archived map by at most 1.931e-10.
  This is a supplementary rank check; archived maps remain the primary reference.
- Default MPI placement initially failed (no allocated slots / mapper failure).
  Explicit localhost slots, `--map-by slot --bind-to none`, resolved it.
- No production tolerance was changed. Verification uses a 1e-10 m R34
  closure bound, above observed numerical error and far below the original
  23 micrometre to 2.2 mm differences.
- New scripts and generated numerical comparisons were reviewed. No production
  diff exists for this task. No MAD-X or COSY executable was rerun.

## Reproduce

From `/Users/adelmann/git/opalx`:

```sh
~/.venv-h6/bin/python output/issue551-r34-20261127/investigate_endpoints.py
~/.venv-h6/bin/python output/issue551-r34-20261127/investigate_endpoints.py --matched-only --eps 5e-6 --step-divisor 40 --tag refined
~/.venv-h6/bin/python output/issue551-r34-20261127/verify_results.py
```

Fresh OPALX rank checks (from each corresponding `opalx-reruns/rankN` directory):

```sh
OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpirun --host localhost:N --map-by slot --bind-to none -np N /Users/adelmann/git/opalx/build_openmp/bin/opalx A-fint0.in --info 2 < /dev/null > run-info2.out 2>&1
```

Replace N by 1 or 2. Original bundle files are never overwritten.

## Consequence for issue 551

The R34 mismatch should be removed from the list of unexplained field-model
differences. It is resolved by comparing the same sections and frames.
The FINT meaning/full-gap convention and physical fringe-geometry questions
remain separate and unresolved. A useful next step is to provide the matched
comparison to the contributor and agree on observation sections for future
full-map comparisons before evaluating alternative field models.
