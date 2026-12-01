# COF, MATCH and linear-map manual revisions

Completed locally on 2026-12-01 in `/Users/adelmann/git/opalx-manual`, branch `codex/latest-master-manual-additions`. No commit, push or deployment. Existing drafts and unrelated modifications preserved; unrelated manual HANDOFF byte-identical.

Code authority: MATCH `9496cd90e9f93688a25bca12f9a6b19baa3d9f0c`, upstream master `89288ced694b96d0f50e71c69469f49ae57264e3`. The experimental MATCH interface is distinguished from master availability.

Scope: revised COF controls, units, output safety and lattice handoff; new transverse MATCH chapter with all eleven attributes, zero-current and restricted coasting-KV models, MOMENTS/solver setup and examples; revised TPS linear-map, covariance and Strang-splitting documentation. Related command, file-format, distribution, solver, option and limitations references updated. See `final-changes.json` and `task.patch` for exact task changes against initial working files.

Validation:
- Source/interface/preservation checks pass: eleven MATCH, twenty-four COF and four global map controls; legacy text and stable IDs retained.
- Manual validator passes: 59 chapters and text-only asset policy.
- Rendered links/anchors pass: 71 HTML pages.
- Browser checks pass: 18 desktop/mobile checks over nine pages; no page overflow, JavaScript or MathJax errors.
- Existing version-selector browser tests: 6/6 pass, 6.2 seconds.
- Final visual inspection: desktop review landing, MATCH attribute table and narrow-screen KV mathematics readable without clipping.
- Whitespace/diff checks pass. No numerical simulations or code tests needed or claimed for this documentation task.

Separate limitation: the documents repository catalogue validation fails at its recorded snapshot (4,659 errors: 4,634 outside this task; 25 internal task-evidence records). No public download assets or catalogue manifest entries changed. See `documents-check-scope.json`; these are not manual rendering failures.

Local review: http://127.0.0.1:64295/cof-match-maps-review.html
The preview server remains running for review and serves the manual checkout's `_site` directory.


## Publication — 2026-12-01

User explicitly authorized push to main. Documentation committed as 482c5e4; merged latest origin/main as 3128fad0eafe5a5cdd35555f68187bd9241c4d01. Merge tree exactly equals reviewed documentation commit (two duplicate-history conflicts resolved with reviewed text). Source59chapters/rendered71pages/diff checks pass again. Pushed HEAD:main and verified remote SHA3128fad0eafe5a5cdd35555f68187bd9241c4d01. Local maintenance files and review drafts excluded; generated site not committed. Deployment not independently checked.
