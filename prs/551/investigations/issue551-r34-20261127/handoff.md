# Issue 551 R34 investigation
Goal: explain OPALX versus Python R34 using reproduction bundle; do not change field model.
Inputs: /Users/adelmann/Downloads/opalx-551-reproduction.zip, extracted unchanged into opalx-551-reproduction/.
Existing working tree changes are unrelated and must remain untouched.
Evidence: Python stops at fixed exit plane; saved A arc path is ~2.19 mm shorter than nominal. OPALX map creation is in OrbitThreader and its map integrator.
Next: inspect map integration endpoint/variables, reproduce Python, test fixed path endpoint, compare full transverse blocks and drift removal.
Status: investigation complete; see REPORT.md.
Result: R34 discrepancy is output-section/frame mismatch. Matching reference
path endpoint plus momentum-normal plane closes all four R34 cases to <1e-11 m;
refined run <2.54e-12 m. Drift/frame algebra predicts integrated blocks to <1.3e-13.
Changed files: new investigate_endpoints.py, verify_results.py, REPORT.md,
this state file and generated CSV/JSON/logs, all under this task directory.
Tests: archive checksums pass; table and analytic output byte-identical;
matched/default and refined numerical checks pass; one/two-rank A-fint0
maps identical using existing executable rev 8467ce03 (not pinned rebuild).
Initial default MPI placement failures resolved with explicit localhost slots.
No production source or archived bundle modifications. Scripts reviewed.
Limits: full 6x6 Python comparison not implemented; small residual horizontal
differences not diagnosed. No FINT or geometry decision inferred from R34 closure.
Next: report findings and agree on common sections for later field-model work.
