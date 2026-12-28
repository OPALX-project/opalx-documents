# Eremey's reply: independent evidence and revised next steps

Source: [issue 551, comment 7289756288](https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7289756288), read on 1 December 2026.

## New evidence

Eremey independently reproduced the endpoint/frame correction using vertical
variational integration. He reports A-fint0 R34=1.047079465999 m and agreement
within 7e-13 m across the four archived A/B cases. He confirms the drift/frame
explanation and the label “after algebraic removal of the two nominal 1 m drifts”.

He reran COSY 10.2 with FR 2.5, ESET=1e-13, and matched reference endpoints,
directions and output frames. He reports first-order vertical-block agreement
at full gaps 0.2, 0.02 and 0.002 m, with maximum R34 difference 8.4e-13 m.
Case-A R43 is 0.037926812012819 /m in COSY and 0.037926812012863 /m in his Python
model. FR 3 gives 0.037334361779046 /m. Thus the previously unexplained ~1.6%
comparison is resolved for the on-momentum vertical block.

These are reported external results. COSY was not rerun locally; the new decks,
outputs and reference states have not yet been archived here. This is not full
6x6 agreement: the original proton/electron decks still need matched species
and variables for that comparison.

He independently confirms the profile integral, I_inside, shrinking-gap sweep,
additive half-gap response and local derivative defects. He agrees with the
proposed full-gap TOTAL per-edge FINT, profile-supplied dynamics, rejection of
inconsistent fixed-profile FINT and explicitly selected legacy behavior.
Treatment of FINT=0 and the current default .5 remains a migration decision.
Contributor agreement does not mean the proposal has been implemented.

## Check against our saved exact candidate

The saved candidate used a fixed nominal output axis. Its R43 must be converted
before comparison with the reference-aligned value. At the same physical
reference endpoint, the decoupled vertical block has no first-order arrival-path
correction from the plane tilt; the slope gains the reference-angle cosine:

    nominal-frame candidate R43 = 0.03792683743929992 /m
    frame cosine = 0.9999993295918932
    reference-aligned candidate R43 = 0.037926812012840636 /m
    candidate minus reported COSY = 2.16355e-14 /m.

This uses the saved reference momentum, with no field fit or trajectory change.
It checks R43 specifically; Eremey's complete vertical-block agreement remains
reported external evidence until its artifacts are archived.

Reproduce with:

    ~/.venv-h6/bin/python output/issue551-maxwell-field-20261127/reconcile_eremey_reply.py

## Revised next steps

1. Mark the R34 endpoint/frame and apparent COSY vertical-block discrepancies
   resolved. Preserve the archived legacy comparison. Use FR 2.5 with matched
   sections/frames as the external on-momentum vertical benchmark, and archive
   the new decks, outputs, ESET and reference states before making machine-checked
   regression expectations from them.
2. Resolve the candidate's admissible domain: complex-pole margin, physical
   aperture, horizontal region, overlap, profile parameterization and support/tail
   treatment. The default pole at |y|/g=.52517 and the FINT=.1 width-stretch pole
   inside the physical aperture remain constraints. Eremey's checks do not
   address or remove them.
3. Establish a common-section, common-species external 6x6 benchmark. Extend
   validation to finite pole-face-angle conventions, both edges and the hard-edge
   limit. The standalone candidate's bend-sign, tilted-plane Maxwell and
   internal full-map checks already pass, but do not replace independent
   finite-angle physical benchmarks.
4. Specify the total-FINT/profile input contract and explicit legacy/default
   migration. Do not fit arbitrary FINT through width changes without checking
   the analytic domain and aperture.
5. After these decisions and checks, port the selected model into an opt-in native
   path and validate host/device/MPI behavior, field selection, supported
   multipoles, documentation and independently justified references.

No production changes, baseline regeneration or remote comment were made.
