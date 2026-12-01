# In-progress KV command integration

Source checkout /Users/adelmann/git/opalx-match at base69763c5b7, uncommitted.
New files: Distribution/Kv.h/.cpp, SpaceCharge/Analytic3D/CoastingKvAlgorithm.h/.cpp,
unit_tests/Distribution/TestKv.cpp. Modified COF retains runtime lattice/reference
owned through Runtime, MatchCmd exposes SPACECHARGE=KV,CURRENT,EMITTANCES_N,NS,
MAXIT,DAMPING,FDSTEP,RICHARDSON. Zero-current API preserved. JSON KV schema2 has
folded x/y eigenphases, matrix and diagnostics; no invented full winding tune.
TrackRun samples true S3 shell (Hopf parameterization), inverse section projection,
independent uniform longitudinal widths and enforces matching KV fieldsolver/current.
SpaceChargeConfig variant adds CoastingKvConfig, factory uses existing interface.
Tracking computes live global spatial covariance and E/B of linear infinite ellipse,
current independent of BCHARGE/SIGMAZ. Device kernel, CPU host setup and MPI moments.

Added native six-cell C++ MATCH command success/lifecycle/snapshot test and strict
seam fixture. TestKv two-rank initial fixture missed collective create(0) on empty
rank; fixed. Host mirror snapshots initially aliased E; fixed with create_mirror.
Sampler and force tests now pass one/two ranks. Initial CTest invoked before new
executables finished linking; not evidence. Final complete suite still outstanding.

Real DBA COF/MATCH input first found C1_Q/C1_D2 roundoff overlap (both half-open
transforms claim a seam by ulps). Guard now accepts ONLY two aligned conventional
exit/entrance endpoints within64epsilon*max(1,norm(labR)); field summation unchanged;
resolved overlaps/RF still rejected. Diagnostic identifies full owner list/location.
A second rejection C2_B1/C5_B1 arose from effectively infinite default bend apertures.
New dba-kv/lattice.in has finite test chambers; original dba unchanged. Parser initially
forbids finite APERTURE at HGAP=0. Under implementation: SBEND ideal hard-edge zero
gap permits explicit chamber; HAPERT still needs positive pole gap. Existing TestOpalBend
expectations must be adapted specifically for SBEND (RBEND unchanged), regression added.

Example package: /Users/adelmann/git/rings/match-test/dba-kv, input files only, no scripts.
setup.in, lattice.in, track.in, zero-current.in,100a.in,1000a.in,cof-match.in.
They use CURRENT_A,NS_SC,N_PARTICLES; defaultNS16,N65536,DT12.5ps. All evidence and
analysis scripts outside examples under prs/693/match-694/kv-command.
Smoke logs distinguish original rejection, roundoff seam and far support overlap,
and parser zero-HGAP rejection. None is a validated final run yet.

Next: finish bend regression and command fixture errors (initial unknown exception
was missing BEAM NALLOC; now set1), rebuild, focused tests, successful DBA sourcepass,
run input-level one-turn and numerical refinement and sampling, fullsuite MPI/doc/
format/diff review. No commits/push requested until results shown. Overlaps deferred.

## Update: native validation findings and model decision

COF/MATCH input now passes 1000A NS16 in24 iterations, periodic5.1594e-9.
All8 focused targets passed (including command and sampler MPI) before latest
force-closure edits. Test command now includes native6-cell ring construction,
retained lattice/species independence, rerun failures and numeric broadcasts.
New sampler initially omitted full longitudinal reference momentum; fixed and
regression added (meanPz=referenceU). Command fixture gmsg initialized explicitly;
missing NALLOC and wrong setter for predefined integrator were fixture bugs, fixed.

Ordinary fixed-step native Boris on hard-edge DBA smeared crossings badly:1000A
N65536 DT12.5ps lost1987particles, horizontal emit0.00657 (unacceptable, retained
smoke evidence). Extend EXISTING synchronized boundary controller to STATELESS KV
only, preserving PIC policy. It recomputes RMS on rejected uncommitted drifts.
Old physical-E/B N256 boundary run is still active (exec session9864), nearing
return at140ksteps17.7m. It already shows ~0.17MeV energy variation, exposing
longitudinal dynamics outside the intended fixed-energy transverse coasting model.

Latest code (build session3295) represents the same 4D coasting force as effective
E=physicalE/gamma_ref^2,B=0, not physical self E/B diagnostics; fixed reference
beta/gamma. Spin rejected. This is explicit in Doxygen and RUN logs and announced
to user. No finite-bunch 6D claim. Xfields primary kernel likewise applies
transverse px/py kicks with (1-beta0^2) and separately optional longitudinal kick:
https://raw.githubusercontent.com/xsuite/xfields/main/xfields/beam_elements/spacecharge_src/spacechargebigaussian.h
The matching core and tensor/quadrature APIs remain unchanged. Need fresh tests
and native examples with THIS force closure; no final numerical success yet.

Analyze helper analyze.mjs outside examples reads raw HDF5 using h5dump -b LE and
Node buffers, initial moments from stdout and final covariance. It projects to
field-free planar section with x-=px/pz*z,y-=py/pz*z. HDF TaitBryantAngles is
unwritten in existing code, so do not claim general3D reconstruction.

Next: finish focused tests of latest closure, native N256 examples one/two ranks,
NS and DT refinement, statistical sampler convergence/histograms, full195target
suite MPI, Doxygen,format,diff review. Default demo particle count should be small
for existing all-particle boundary-controller cost; high-statistics sampling tested
independently in C++ fixtures. Keep all .md and scripts in prs/693; examples inputs
only. No commit/push authorization for current implementation stage.

## Latest (continuation checkpoint)
Physical E/B boundary run completed:240/256 survivors, final covariance L2~2022,
x emittance0.00383 versus target2e-6. This is unacceptable for the 4D closure.
Code now explicitly uses force-equivalent reference-velocity E/gamma_ref^2,B=0,
with fixed beta/gamma from species reference and spin rejected. Same transverse
coasting model as matcher; full E/B/6D equilibrium deferred. All8 focused targets
passed after this force closure edit (kv-command-focused-latest.log).

Native validation of latest closure running in directory runs/closure-1000-n256,
exec session89927. At40ksteps6m energy remains250MeV, no losses yet. Uses native
Boris and EXISTING synchronized all-particle boundary controller, enabled only for
statelessKV in TrackRun; PIC eligibility unchanged. It likely takes~3min per256
particle turn due hundreds of thousands boundary substeps (performance known).
Physical-E/B experiment was separate runs/boundary-1000-n256; do not mistake it
for current model validation. Initial smoke65k native run also retained as failed.

Build session84965 running latest additions: statistical sampler test atN256,
4096,65536, four seeds; tests report RMS covariance error without sample whitening.
DistributionType::KV moved to enum tail to preserve old numeric values. PrintInfo
KV special branch hides irrelevant NX=0 and declares force-closure scope. JSON
tracking_force_model and residual metric/tolerances are explicit; KV broadcast
packed21doubles has no unused slot. More docs updated, need clang-format again.
Permanent inputs now default256 particles (all-particle boundary controller cost),
NS16,DT12.5ps; setup comments explain sample noise/model. Source markerstateless
backend prototypes and docs are uncommitted. No commits/push yet.

Remaining: analyze successful native closure, one/two ranks for0/100/1000A;
NS/refinement and DT checks; sampler ensemble numbers/histograms; full195 CTest
suite and17+2MPI targets; zero-warning build/Doxygen; format/diff review; RESULTS
and final clear limitations. Can run two native cases concurrently; never use
experimental boundary stride or new launch pattern. Standard mpiexec as examples.

## Completed validation — supersedes previous pending checkpoints

Date: 2026-11-30. Source: /Users/adelmann/git/opalx-match.
Branch: 694-add-named-match-command-part1. Base: 69763c5b735bcf6e3375624e7b9aa32a489f0cb9.

## Goal and result

Connected retained COF external transport to the existing transverse coasting KV
outer solver, added true KV-shell particle sampling and a consistent analytic
transverse RMS tracking backend through the existing space-charge interface.
All code is uncommitted. No push or external message has been made.

## Validation

- Final complete CTest: 195/195 targets passed, including 18 two-rank targets, 73.40 s.
  Seven pre-existing conditional GTest cases skipped; no CTest target skipped.
- Native DBA input runs: 0/100/1000 A, one/two ranks, all 256 particles survive
  one directed turn with full charge. COF/MATCH JSON identical across rank counts.
- Maximum one-turn normalized plane-emittance change relative to actual sample:
  0.06076%. Covariance errors remain affected by finite sampling.
- Input-level NS=2/4/8/16/32 phase errors refine by factors 3.9993–4.0062.
- Native DT halving at 1000 A: scaled final covariance change 9.2567e-5.
- Four-seed C++ sampler tests show N^-1/2 convergence; these are distinct from
  native COF/MATCH input runs. Native one-turn histograms and density L2 retained.
- Release/OpenMP Clang 21.1.8 build and focused Doxygen: zero warnings.
- Final clang-format dry-run/Werror, git diff --check and source-hash check pass.

## Design and scope

- Current is an explicit coasting magnitude, independent of BCHARGE and SIGMAZ.
- MATCH exports folded particle eigenphases; full tune winding is not inferred.
- KV tracking uses reference-velocity transverse force-equivalent E, B=0.
  It is the same 4D coasting approximation as MATCH, not physical self E/B or a
  longitudinal/finite-bunch 6D equilibrium. Spin is rejected.
- Numerical seam recognition only allows unresolved aligned conventional joins;
  resolved overlaps remain rejected. Overlapping elements remain deferred.
- Ideal zero-HGAP SBEND can use an independent finite chamber APERTURE; examples
  use 50 mm half-apertures. Original DBA examples unchanged.
- Existing synchronized boundary controller reused for stateless KV. No new
  launch pattern, relaxed optics tolerance or timeout change. Cost at large N
  remains a performance limitation. GPU hardware not tested locally.

## Files and evidence

- Full API/physics/results: RESULTS.md.
- Final diff, including new source/tests: review.patch.
- Numeric results/provenance: results.json, validation-all.json, tested-source-hashes.json.
- Complete suite: ctest-final.log, ctest-final.xml, ctest-final-detail.log, unit-summary.json.
- Figures: dba-one-turn-histograms.png/.pdf, sampling-convergence.png/.pdf.
- Reproduction scripts and raw run outputs are retained here. Failed exploratory
  physical-E/B/fixed-step smoke runs are explicitly excluded from final validation.
- Input-only examples: /Users/adelmann/git/rings/match-test/dba-kv.

## Next step

Show user results and await review/commit instruction. No required tests remain.
No task-owned validation process remains running.

## Published — supersedes uncommitted checkpoints

Source: /Users/adelmann/git/opalx-match
Branch: 694-add-named-match-command-part1
Commit: 27a4f6d1a862d4d6ba4c33644d54262aeed897b6
Commit URL: https://github.com/OPALX-project/OPALX/commit/27a4f6d1a862d4d6ba4c33644d54262aeed897b6
Issue: https://github.com/OPALX-project/OPALX/issues/694 (open; updated and read back verbatim)

## Completed publication

The user authorized commit/push and updating #694. All 34 committed files were
verified against the validated SHA-256 snapshot. Origin now points to this commit;
the source working tree is clean. The issue body records completed command, KV
distribution and tracking integration, test results and remaining scope.

## Validation

195/195 CTest targets passed, including 18 two-rank targets, in 73.40 s.
Seven pre-existing conditional GTest cases skipped; no target/new regression skipped.
Actual native DBA COF/MATCH/one-turn runs at 0/100/1000 A, one/two ranks, retain all
256 particles and charge. Max emittance change from actual initial sample 0.06076%.
NS refinement factors 3.9993–4.0062; sampler N^-1/2 convergence; native DT check.
Build and focused Doxygen warning-free. Format/diff checks pass. The published
source matches this earlier completed validation exactly; tests were not repeated
merely for committing. GPU hardware not tested locally.

## Scope and deferred work

Transverse uncoupled coasting KV only, with explicit current, retained COF runtime,
true KV shell sampler and reference-velocity transverse RMS force-equivalent E,
B=0, no longitudinal force, no physical self E/B/spin diagnostics. Full finite-bunch
6D/longitudinal and Gaussian matching remain future work. Overlapping elements
remain deferred; resolved overlaps are rejected. Only numerical aligned hard-edge
seams are accepted within the documented roundoff scale.

## Evidence

RESULTS.md, results.json, publication.json, issue-694-publication-verified.json,
review.patch, source hashes, complete test logs, numerical outputs and plots live
here. Input-only examples: /Users/adelmann/git/rings/match-test/dba-kv.
No example/document repository commit or push was included in this request.
No current task-owned process remains running. No required task work remains.
