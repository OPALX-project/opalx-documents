# Maxwell-consistent face-normal candidate (standalone)
Goal: derive and validate using issue551 bundle; production model unchanged.
Plan: exact harmonic continuation f(d+i y) of each Enge profile, combine by
linear superposition f_in+f_out-1 to avoid min/axis switches and hard cutoffs.
Scalar potential Im[A_in(d_in+i y)+A_out(d_out+i y)]-y, A'=f.
Domain: local wedge/beam aperture, away from analytic Enge complex poles;
not a globally localized field or magnet-design solution. Assess overlap and poles.
Validation: analytic and finite-difference curl/div; potential gradient; bundle
near-axis equivalence; 6x6 Lorentz variational maps with event correction,
canonical and slope encodings; step/FD checks, bend sign and gap/hard-edge sweep,
nonlinear vertical Taylor convergence, per-edge integrals.
No production source, baseline or manual edits. No new remote comments.

Status: derivation and standalone validation complete. See DERIVATION.md and RUN.md.
Files: field_model.py, validate.py, extended_checks.py, plot_validation.py;
JSON/CSV numerical artifacts and PNG/PDF/SVG figure in this directory only.
Results: exact analytic field (away from poles) satisfies Maxwell; independent
potential gradient and FD Jacobian checks pass. Full 6x6 event-corrected
variational maps agree with independent ray differences to <5.1e-10 under 1m
length normalization; canonical symplectic residual <5.5e-13. Bundle perp maps
agree within 3.1e-9. Gap sweep approaches archived hardedge; bend mirror,
tilted planes, rotated coordinates and mismatched field strength checks pass.
Nonlinear y/g<=.4 rays remain within .41817; step refinement <9.3e-14;
momentum conserved to <1.2e-15. Taylor convergence quantified; near aperture
low-order truncations remain inaccurate.
Important new limit: default closest Enge pole at d/g=-.689292646619,
|y|/g=.525170331319, just outside physical half gap .5g. Exhaustive bounded
double-precision branch search, not interval proof. FINT=.1 width stretch
puts pole at .14214596647g INSIDE physical aperture, so prior quadrature-only
target-profile feasibility does NOT establish full-aperture field validity.
Two-face superposition is smooth and Maxwell but local, not globally localized;
strong overlap can reverse body field (g=3 stress example), excluded physically.
Failures: no numerical validation failed. Initial plotting font-cache warnings
resolved with temporary cache configuration. Figure visually inspected.
Checks: all archive SHA256SUMS; py_compile; main/extended validation pass;
no production diffs. Native MPI irrelevant to standalone serial code; previous
task's unchanged OPALX n1/n2 check retained. No external COSY runtime available.
Update 2026-12-01: read Eremey comment 7289756288; independent confirmation of
R34/frame correction and reported FR2.5 vertical-block agreement resolves both
previous vertical discrepancies. See EREMEY-REPLY-20261201.md.
Local saved candidate converted to reference-aligned R43=.037926812012840636;
reported COSY .037926812012819 differs by 2.16e-14 /m. New reproducible check
reconcile_eremey_reply.py passes; eremey_comparison.json records evidence.
New COSY decks/outputs not yet local; external full6x6 agreement remains open.
Next: archive FR2.5 artifacts when available; resolve aperture/pole/overlap/support
contract, establish matched-species external full-map and finite-angle benchmarks,
then consider opt-in native integration. No production changes or remote posts.
