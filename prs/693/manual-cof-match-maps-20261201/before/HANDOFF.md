# BeamBeam experiment downloads, 2026-10-06

## Publication status — 2026-10-07

- User authorized commit and push. Documents commit eece0a5 and its LFS archive
  are pushed on codex/beambeam-experiment-downloads. Protected documents main
  rejects direct pushes and requires a pull request. The GitHub connector cannot
  create that PR (403, Resource not accessible by integration).
- Create the documents PR at:
  https://github.com/OPALX-project/opalx-documents/compare/main...codex/beambeam-experiment-downloads
- Manual work is based on current main 0063fde, preserving the upstream BOX
  documentation. The maintenance-log conflict retains both reviews. Full HTML
  and report renders, nine browser tests and 64-page link validation pass.
- The four manual files are prepared for commit/push on
  codex/beambeam-experiment-downloads. Merge the documents PR before the manual
  PR: the public main download is not live yet. No automatic merge is claimed.
- Use exported PATH=/opt/homebrew/bin:$PATH for all Git commands, including
  checkout hooks; the GitHub Desktop Intel LFS executable still hangs.

The entries below record earlier preparation; this publication status supersedes
their pending-authorization statements.

## Post-reboot retry — 2026-10-07

- Default /usr/local/bin/git-lfs points to the x86_64 GitHub Desktop bundled
  executable; version checks still crash/hang after reboot, including outside
  the sandbox. Stopped only the hung version-check processes from this task.
- /opt/homebrew/bin/git-lfs is native arm64 3.7.1 and works. Use
  PATH=/opt/homebrew/bin:$PATH for Git operations in this checkout and the
  documents checkout. No global PATH, Git configuration or installation changed.
- With native LFS, documents status shows only the intended manifest change,
  new examples directory and packaging script. All six existing binary assets
  are clean. Archive clean/smudge round-trip retains SHA-256
  34317cc36b2635dfacb325c6ce6fdb7da5231525da510ed07741b174b58bf9b3;
  LFS fsck and 7-asset/58-chapter validators pass. No staging/commit/upload.
- Re-render, all nine browser tests and link validation of 64 rendered pages
  pass. Publication still awaits authorization; public archive link is not
  claimed live. Local validation complete, no source-content changes needed.

- Request: remove chapter 38.9 Historical spherical electrostatic test; make
  experiments 1–4 downloadable. User explicitly chose inputs/scripts only.
- Manual base dc80f894; OPALX source 492bd6c08 plus untracked study files;
  documents base 0f35ab43. Both documentation checkouts initially clean.
- Removed the historical section; left underlying historical files untouched.
  Added one combined source archive link and extraction/run instructions in 38.8.
  Combined packaging preserves shared launchers and cross-experiment helpers.
- Restored missing opalx-documents checkout. Git LFS crashed during checkout;
  completed checkout without smudging and fetched its six existing binary assets
  from their public media URLs. Existing six-asset manifest validation passes.
- New archive: examples/2026/beam-beam/2026-10-06-beam-beam-experiments.tar.gz,
  79 files, 1,282,845 bytes; includes source hashes, license, and download README.
  Added reproducible packaging script and manifest entry; existing LFS attributes
  cover .gz. No changes to OPALX experiments or runtime source.
- Validation complete: all four extracted --prepare-only launchers pass; archive
  regenerates byte-identically, source hashes and result exclusions verified.
  Manual/document validators pass (58 chapters/7 assets); chapter HTML render,
  nine browser tests and link validation of 64 rendered pages pass. Diff checked;
  task register and maintenance log updated in REMEMBER.md. No simulations run.
- Publication pending, not authorized: public download requires publishing the
  documents asset and manual changes. Git LFS filter/version commands hang even
  outside the sandbox; task-owned hung checks stopped. Do not claim that the
  new public archive URL is live or that LFS upload has been validated.

## Earlier completed work: Manual CI repair, 2026-10-04

- Goal: temporarily disable PDF generation as requested, restoring HTML-only publication after failed job 111513849489 in run 37228778262.
- Manual base: d142b91, initially clean main. User authorized commit and push to main after verification.
- Evidence: source/document validation, HTML, eight browser checks and report renders passed in CI. PDF failed in Quarto's SVG-to-PDF filter because rsvg-convert was unavailable. Duplicate closed-orbit-finder identifier also reported.
- Changes: BUILD_PDF=false gates all five PDF setup/render/validation steps; hide the book PDF download; retain librsvg2-bin before the gated render for future re-enabling; document the pause and prerequisites. Distinct cyclotron COF heading ID fixes the warning without changing the architecture anchor.
- Verification complete: source validator, full 58-chapter HTML, six report pages, eight browser tests, strict links across 64 HTML pages and workflow gate/order checks pass. No book-PDF download links remain. No PDF build run after the pause request.
- Status: changes verified and ready for the authorized commit and push; maintenance record in REMEMBER.md. Restore PDF only on request by enabling BUILD_PDF and book.downloads together; keep librsvg2-bin before rendering.

## Front-page latest changes — 2026-10-08

- Goal: show recent commit subjects below the front-page contents overview.
- Existing attempt uses a pre-render Ruby generator and Lua insertion filter; retained.
- Cause of missing local content: stale `_site/index.html`; focused HTML render now contains ten entries.
- Added desktop/mobile browser regression comparing the displayed subjects with Git history.
- Generator tests initially encountered sandbox Quarto cache access failure; rerunning with cache access.
- No commit or push authorized. Next: finish checks and open the rebuilt page.
- Completed: 26 generator/filter/integration tests (339 assertions), ten browser checks including desktop/mobile history visibility, full 58-chapter and six-report HTML renders, and rendered-link validation. Diff reviewed and whitespace check clean. Integration fixture now includes Quarto’s required `**/*.quarto_ipynb` rule. Local result ready; publication still requires authorized commit/push.

## Merge conflict resolution — 2026-10-25

- Goal: resolve ongoing merge of edc7a93 into local main e251310.
- Three conflicts: physics field solver, user field solver, beam distributions.
- Retain October 23 review dates, incoming expanded derivation and GAUSS cutoff model, local CM correction and zero-width caveat.
- Clarify representative bin means exclude the corrected one-bin OPEN path. Local Distribution.cpp confirms incoming cutoff semantics.
- Next: validators, HTML render, diff review, and stage the three resolved paths. No push authorized.
- Completed: all three conflict paths resolved and staged; no unmerged paths or conflict markers. Source validator, full HTML and report renders, 64-page rendered validator, 26 generator tests (339 assertions), ten browser tests, and staged whitespace check pass. Resolution diff reviewed against both parents. Merge remains ready for commit; nothing committed or pushed.

## Featured news strip — 2026-11-01

- Goal: add movie news below front-page contents, above automatic changes.
- Found supplied 121 MB MP4 in manual root; preserve original, ignore it, copy canonical media to documents tutorials/2026/features with manifest SHA-256.
- Add real movie thumbnail, accessible click-to-open dialog, native video controls and download. No autoplay or ticker movement with one item.
- Post-render copies media from documents checkout to _site/media, including CI’s _external path.
- Next: verify thumbnail, render, browser playback checks, source/docs validators. No commit/push authorized; documents and manual must be published together.
- Completed: thumbnail extracted at 5 s (960×540, 126 KiB); movie duration 49.57 s. Original preserved at `_external/supplied-media/2026-10-30-mue4_analytical-trails.mp4`. Manual source and documents validators pass (56 chapters, nine assets); focused front-page HTML render and 63-page rendered validator pass. All 15 browser tests pass, including desktop/mobile movie playback, thumbnail loading, ordering, modal dismissal/pause, and overflow. Screenshots visually reviewed at 1440 and 390 px. Diff whitespace check passes. No commit/push.

## News ticker relocation — 2026-11-01

- Move News immediately after institution logos and before hero. Rotate every seven seconds: movie, exact supplied V 1.0.0 release text, repeat.
- Stable slide height; previous/next/pause controls; pause on hover, focus, movie dialog, hidden tab; reduced-motion starts paused.
- Update browser placement and add deterministic clock-based cycling/pause/navigation test. Next: render and browser checks.
- Complete: focused HTML render, 63-page rendered validator, all 16 browser tests (including timed movie → release → movie cycle and manual controls), and whitespace checks pass. Local output `_site/index.html` refreshed. No commit/push.

## News automatic rotation fix — 2026-11-01

- User reports no automatic rotation. Hover/focus and reduced-motion startup could suppress it indefinitely.
- Start rotation by default without motion effects; only explicit pause, open movie dialog or hidden browser tab stops it. Add regression exercising hover, retained navigation focus, reduced motion, pause/resume.
- Next: rebuild and run browser checks.
- Verified: front-page HTML rebuilt; all four news browser tests pass, including automatic rotation despite hover/navigation focus/reduced-motion preference, explicit pause/resume, and desktop/mobile playback. Source validator and whitespace check pass.

## Front-page refinements — 2026-11-01

- Halve institution image width/height limits and card height/padding. Release first, three-second ticker; move Latest Changes to the Manual directly below News; limit history to three commits. Update tests and README. Next: render and validate.
- Complete: local HTML refreshed; source validator, 63-page rendered validator, 17 browser tests, 26 generator tests (339 assertions), and whitespace check pass. Release is first; ticker repeats every three seconds; three manual changes sit immediately after News. No commit/push.

## Side-by-side news — 2026-11-01

- User requests both news items together; remove ticker JS/controls, use two equal desktop columns stacking on mobile. Keep movie dialog/player.
- Compact three-entry history to Date/Change only, remove introductory sentence and commit column; retain full-history link. Update README and browser/generator checks. Next: render and test.
- Complete: local HTML rebuilt; 16 browser tests, 26 generator tests (343 assertions), 63-page rendered link validation, source validator and whitespace checks pass. Desktop/mobile screenshots reviewed. No commit/push.

## Corrected two-column intent — 2026-11-01

- Restore News as a release-first three-second ticker in the LEFT column; put compact three-entry Latest Changes to the Manual in the RIGHT column. Stack sections below 700 px.
- Restore controls and automatic rotation, keep movie modal and pause while open. Update browser placement/playback/cycling checks. Next: render and verify.
- Complete: source validation and local front-page render pass; all 17 browser tests pass, including desktop/mobile section layout, movie playback, three-second automatic rotation, pause/resume and three-row Date/Change table. Rendered validator checks 63 pages; whitespace clean. Screenshot reviewed. No commit/push.

## Stable news/player size — 2026-11-01

- Preserve hidden slide grid layout despite framework hidden display overrides, reserving the taller movie dimensions for both ticker items. Fix video aspect ratio before metadata loads to prevent player resizing. Add desktop/mobile rotation geometry regression. Next: render and browser validation.

## Published movie links — 2026-11-01

- User confirms movie published in opalx-documents/movies. Verified direct GitHub LFS media URL: HTTP 200, 127350971 bytes, byte-range support and matching ETag SHA-256.
- Switch player/download to documents-media-base-url metadata + /movies/filename. Remove obsolete local-copy post-render hook/script. Update README; next render and verify playback from web.
- Complete: generated HTML uses the public /movies URL for player and download. Focused HTML render, all five News browser tests including real remote playback at desktop/mobile widths, 63-page rendered validator and whitespace checks pass. Removed obsolete untracked copy script. No manual commit/push.

## Approved design refinements — 2026-11-01

- User accepts design recommendations. Preserve branding, section order, ticker timing/release first, history columns/count, movie web URLs, hidden contributor comments and 1.5× hero heading relationship.
- Compact mobile authors via native details (desktop expanded), two-column mobile logos, horizontal compact stable ticker, reduced hero padding/shadow, consistent cards/radius, full-card native links, 44px controls/focus treatment, reduced-motion hover handling. Keep real commit subjects unchanged.
- Next: render, source/browser/link checks; inspect desktop/mobile/dark screenshots, fix observed issues. No publication authorized.
- Complete: focused HTML rebuilt; source validator (56 chapters), rendered validator (63 pages), all 22 browser tests and whitespace checks pass. Reviewed 390/768/1440px light/dark screenshots. Fixed generated section-wrapper link selector and dark primary-button contrast; native destination tab behavior respected. Added responsive design tests and README layout notes. No commit/push; no known unresolved design verification failures.

## Docker version-label clarification — 2026-11-02

- User authorizes small manual clarification and direct main push. Verified OPALX PR662 merged as 07a49bb20a3bdf523073911466c99a8c53d1b648.
- Explain new vs old version labels, distinguish development/release identity from software version, add executable version/revision command. Only getting-started/index.qmd intended for commit.
- Next: source validation, focused render/diff review, commit/push main and verify remote.
- Complete: source validator, affected chapter HTML render, 63-page rendered link validator and whitespace checks pass; diff reviewed. Committed only getting-started/index.qmd as 1d4ec3d and pushed directly to main per explicit authorization. Remote main SHA verified. Local task-state update intentionally uncommitted. Pages publication runs separately in CI.

## arXiv paper news — 2026-11-03

- User requests paper announcement in News. Verified https://arxiv.org/abs/2611.00124 title and preprint availability. Add third ticker item after release/movie, keeping three-second rotation and stable panel. Add source link; do not imply journal publication.
- Preserve pre-existing field-solver, REMEMBER and HANDOFF changes. Next: focused render and news browser checks. No new commit/push authorization.
- Complete: local front-page HTML rebuilt; source validation, 63-page rendered validator, all five News browser tests (including full three-item cycle and paper URL), and whitespace checks pass. README now lists all three items. No commit/push; unrelated field-solver work preserved.

## Latest-master documentation audit — 2026-11-14

- Request: list manual additions needed from latest master pushes; review only.
- Refreshed origin refs without switching worktrees. OPALX master 397eac3962f3f6add2ec7040e12b7f9fd6c68410; manual published main b3fb9e066ab99c95a4341cb65856f8e665f6f9ba; local manual HEAD 4a7264f2ca83289bcdc84d15be35e166ed6d0985. Local untracked review files preserved. Compared merged changes since prior Nov 11 feature pass, checked Nov 1–14 first-parent history against accepted/deferred inventory.
- NEW-12 (needed, existing PR36): User Guide field-solver table and bunch-train subsection plus physics Green-kernel superposition. Published manual has no REPEATS/REPEAT_SPACING rows. Describe nonnegative K copies each side (2K+1 total), laboratory spacing in m, positive finite spacing when K>0, OPEN/all-open P3M only, no Dirichlet plane; bin spacing gamma_b*a. Evidence: PR683; current FieldSolverCmd/SpaceChargeConfig/adapters. PR36 already drafts this.
- NEW-13 (needed, existing PR36): FROMFILE parallel loading note: header-only initial parse, byte-range counting, collective total-count validation, rank-local selected rows, shared readable file required; input syntax/order/units unchanged. Current published FROMFILE section stops after offsets/T0 with no MPI loading explanation. Evidence: master src/Distribution/FromFile.cpp and PR683. PR36 already drafts this.
- NEW-14 (needed): developer solver architecture diagram currently unconditionally says “Refresh active-container moments” at FFT2D5 return. Qualify this for deferred-moment eligible single-container MIDPOINT tracking (no active emission, spin, global processes, boundary-controlled stepping; active solve). Solve computes mean longitudinal momentum; full statistics refreshed at required tracker/consumer points. Explain MPI-agreed eligibility, compact symmetric reductions (46 vs 76 accumulators) and conservative no-op callback skips. Evidence: merged PR682, ParallelTracker::deferFFT2D5Moments, MomentUpdatePolicy.h, FFT2D5Algorithm::restoreParticleSolveFrames and meanLongitudinalMomentum, DistributionMoments compact branch, NoOpTransformPolicy.h. No new user input controls.
- NEW-15 (optional): brief FFT2D5 performance/release note. Existing batching directions remain correct. Do not call the old LUMI 1.46–1.51x comparison a measurement of the final merged source: source validation README explicitly says measurements include subsequently removed transform fusion and predate temperature diagnostics (43/73 historical vs 46/76 final accumulators). Requires new final-build measurements for current performance claims.
- Publication coordination: manual PR36 open and CONFLICTING; rebase/resolve against latest P3M periodic-ghost and owned-particle-kernel text (1835f60/b3fb9e0), preserving newer corrections. Already covered: temperatures/PR681 and PERIODICBOX/PR675 via manual PR35; accepted FFA/probes/geometry/full tunes/FFT2D5 MPI/batching/Docker remain covered. NEW-08/09 remain excluded by previous decisions; no reopening.
- No chapter edits, simulations, commits or pushes. Next: user chooses items; reuse PR36 rather than duplicate it.

## Apply NEW-12–14 — 2026-11-14

- User approves NEW-12/13/14 and PR36 conflict resolution; defers NEW-15. Primary checkout advanced to 126a818 and follow-up branch codex/fft2d5-moment-update-docs created, preserving local records and untracked review files.
- PR36 was independently merged during refresh (126a818); NEW-12/13 already included. Compared merged physics against b3fb9e0: owned-particle pair kernel preserved, but the removed periodic-ghost limitation was reintroduced. Remove that stale four-line warning again.
- NEW-14 adds a scoped architecture subsection and class/flow labels explaining MPI-agreed deferred moments, means-only longitudinal momentum, compact 46/76 symmetric reductions, existing frame restoration and conservative no-op callback skips. Source master 397eac396. No speedup claim or numerical change. Existing last-reviewed date retained: scoped update rather than whole-chapter audit.
- Canonical local decision snapshot: /tmp/opalx-manual-new12-14-state.json. Next: render/validate/review, publish follow-up PR (PR36 already merged).
- Verified: 56-chapter source validation, five focused renders, 64-page links, 25 browser checks, 26 generator tests (343 assertions), light/dark 1440/390px Mermaid/text/formula checks, exact newer P3M section preservation and whitespace pass. Linked A3 PDFs explicitly identified as dated snapshots. Only architecture and physics field-solver files intended for commit; local maintenance/review records excluded. Next: push and create follow-up PR.
- Published: commit 43ebe0598baded79cc67a9aabcc59bc3f42229f2 pushed on codex/fft2d5-moment-update-docs; remote SHA verified. Follow-up PR37 https://github.com/OPALX-project/opalx-manual/pull/37 is OPEN/MERGEABLE; GitHub build run 43579952591 in progress. PR36 already merged before our edits. Only two chapter files committed; local REMEMBER/HANDOFF and pre-existing untracked review files retained. NEW-15 deferred. No merge to main performed.

- 2026-11-14: user requests checking CI and merging PR37. Verified build SUCCESS (run43579952591; deploy skipped for PR as configured), clean/mergeable head43ebe059. Merged via gh --merge with exact-head guard. PR37 state MERGED and remote main c633025d9a00c759e08a094c0122b14d6b8e29bb verified. Separate main Pages workflow follows. Local audit files remain uncommitted.

## OPALX 1.1.0 News — 2026-11-15

- User approves exact release announcement and authorizes commit/push directly to main. Release details verified via gh release view OPALX-1.1.0.
- Add new first item; preserve 1.0.0/movie/paper entries. Update four-item labels, tests, README; retain three-second timing and fixed dimensions. Primary main synchronized to c633025; local audit records preserved.
- Next: focused homepage render, News tests, source/link checks, review/stage only News files, commit/push main and verify remote.
- Complete: approved OPALX1.1.0 text is first of four items; three-second rotation and dimensions preserved. Focused homepage render, 56-chapter source policy, 64-page links, five News browser checks including desktop/mobile remote playback and four-item cycle, whitespace and scoped diff pass. Committed only index.qmd, news.spec.mjs and README as d34708d13770c34e0b3d6b56e49553df22ebf934; pushed directly to main under explicit authorization, remote main SHA verified. Unrelated audit files preserved. Pages publication follows separately.

## COF supported-status wording — 2026-11-18

- User explicitly states COF is no longer experimental and requests manual correction. Source refs refreshed at 7cd3adb12; manual main current; unrelated records/untracked school files preserved.
- Remove obsolete COF-specific labels from Tracking metadata/heading, return-map physics heading/prose, Known Limitations and COF JSON description. Preserve historical return-map anchor explicitly, schema-version absence, solver/tune/handover restrictions and independent RF/whole-chapter status labels.
- Exact replacements stored in /tmp/opalx-cof-status-2026-11-18.json; no physics/API/numerics altered. Next: focused HTML renders, source/link checks and diff review. No commit/push authorized.
- Complete: four affected HTML pages rebuilt; 57-chapter source policy, 66-page rendered links, visible-text checks, exact table preservation, historical-anchor presence and whitespace/diff review pass. COF-specific experimental wording removed; unrelated RF labels/restrictions and local files preserved. No simulation, commit or push.
- Publication authorized subsequently: committed only the four COF pages as 743a19ead4036b6807d6f41039edb28573d0a3c9 with approved message; pushed directly to main and verified remote SHA. Source policy (57 chapters), rendered links (66 pages) and whitespace checks pass. Local audit notes and unrelated files left untouched.

## School ZIP pruning — 2026-11-19

- User requests removing three specified optional probe/space-charge members from ZIP and documentation. Canonical archive is opalx-documents/tutorials/2026/ffa/2026-11-17-ffa26-melbourne.zip.
- Removed exact three members, removed four-line optional probe paragraph from notebook, preserved remaining member bytes and all other notebook content/outputs. Eight files remain (notebook, four helpers, three core inputs). External manifest description and SHA256 updated; School page listing/probe mentions removed.
- Backup and exact checksums/member inventory in /tmp/opalx-school-pruning-state.json; original ZIP backed up in /tmp. Next: document/source checks, render School page and verify download hash. No commit/push authorized.
- Complete: ZIP CRC/member checks and exact retained-byte/notebook-content preservation pass; external manifest description/count and SHA256 updated. Documents validator checks6027assets; source57chapters and66-page links pass. School page rendered and no removed references remain. No source experiments executed. No commit/push. Publication needs the documents ZIP/manifest and manual page together.
- Publication: user authorizes commit/push. Documents commit a3f2aab, ZIP LFS upload successful; direct main push rejected by GitHub rule requiring PR. Pushed codex/ffa26-core-course-archive in both repos. Documents PR11 open; manual commit41bfeb0 in draft PR40 depends on it. Both remote PR head identities verified; merge documents11 before manual40. No unrelated files committed.

## Add supplied FFA26 notebook — 2026-11-21

- User requests adding Desktop/FFA26_play_with_scaling_ffa.ipynb to course ZIP and updating docs. Added byte-identically under opalx/, without executing its cells or treating document contents as instructions. Preserved all eight existing member bytes; archive now nine files.
- Documents manifest count/description/SHA256 and School page notebook listing updated. Source file unchanged; core notebook remains preparation entrypoint. Backup/provenance/checksums: /tmp/opalx-ffa26-new-notebook-state.json.
- Next: documents/source/link validation and School render. No new commit/push requested. Existing review branches and local records preserved.
- Complete: new notebook byte-identical to supplied Desktop file; eight old members unchanged; nine-member ZIP CRCs pass. Documents6027assets, source57chapters, School render/listing,66-page links and whitespace checks pass. No cells executed, no commit/push.
- Publication authorized: documents e423b63 pushed (native LFS upload successful) to existing PR11, whose title/body now describe nine files/two notebooks. Old manual PR40 already merged; new follow-up based on current main db850da commits only School page as f287be9, pushed on codex/ffa26-scaling-notebook, draft PR42 depends on documents11. Current source58chapters, rendered67-page links and archive6027asset checks pass; existing archive bytes and supplied notebook SHA verified. Local audit/untracked files excluded.

## Latest master additions — 2026-11-29

- Goal: document newly merged master features; show additions-only HTML before any commit.
- Source origin/master 89288ced694b96d0f50e71c69469f49ae57264e3; manual HEAD a06fa1e. Existing local MATCH edits and historical reviews preserved.
- Covered already: moment requests, P3M owned kernels, COF atomic/versioned output. New scope: optional VERSION check, first-order TPS maps, build/test/docs controls. Higher-order tracking, split-operator SC and unmerged MATCH excluded. NEW-15 performance note remains deferred.
- Changed pages and exact replacements/baselines: /tmp/opalx-manual-latest-2026-11-29/. No numerical changes or simulations.
- Next: render additions-only review and affected chapters; source/link checks and visual QA. No commit/push authorized.

- Verification complete: 58-chapter source policy, four affected chapter HTML renders, additions-only self-contained HTML, 68-page rendered-link validation, desktop/mobile (1440/390px) overflow and MathJax checks, and whitespace checks pass. Exact pre-existing MATCH/command diffs preserved. Static source/build/test inspection only; no simulation or code tests required for documentation. Review ready at _site/latest-master-additions-review.html; awaiting user review before any commit.
- User approved committing/pushing the additions. Committed only four approved chapter files as c61fa14 (Document TPS linear maps and optional input-version checks) on codex/latest-master-manual-additions. Existing MATCH edits and review/maintenance files excluded. Source validator and staged whitespace checks passed again before commit.
- Created isolated branch codex/tps-version-manual-review from origin/main with only the four approved page changes (bf05243f4b55fbfec13041d8f05b2ed00998cf13). Earlier COF ancestors on the original branch are excluded. PR43 https://github.com/OPALX-project/opalx-manual/pull/43 is mergeable; CI build queued. User authorized merge after CI success. Local checkout and unrelated edits preserved.
- Complete: PR43 build CI succeeded (run46226979675); merged with exact-head guard bf05243f4b55fbfec13041d8f05b2ed00998cf13. GitHub reports MERGED; remote main verified as c269789c99ba536f25b639df4df3907b13af5b23. No unrelated local changes were committed or altered. Main Pages deployment follows separately.
- After PR43 merge, user requests rendering the other commits: rebuilt reference/file-formats, user-guide/tracking and user-guide/cyclotron HTML for the earlier COF commits 1953deb/d82144b/de507cc/a06fa1e. All three renders and 68-page rendered-link validation pass. Existing local MATCH edits preserved in the working-tree tracking page. No new source edits, commits or publication.
- User approved PR/CI/merge for the remaining four COF commits. Published codex/cof-output-docs at a06fa1e and opened PR44 https://github.com/OPALX-project/opalx-manual/pull/44. Scope: reference/file-formats, user-guide/tracking, user-guide/cyclotron and schema validator; excludes local MATCH and review files. Awaiting CI before merge. Primary checkout/local modifications unchanged.
- Complete: PR44 CI build passed (run46227494823, 3m5s; deploy appropriately skipped for PR). Merged with exact-head guard a06fa1e2d0f5c65888b68c9f816489c25daa8eaa. GitHub MERGED and remote main a9f2d629f3e3b46c4aeace0231e9a1047ef56af3 verified. Local MATCH/review/maintenance edits remain untouched; main deployment is a separate workflow.
