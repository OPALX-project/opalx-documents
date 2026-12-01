import fs from 'node:fs';
const v=JSON.parse(fs.readFileSync('validation.json')),verification=JSON.parse(fs.readFileSync('verification.json'));
if(v.nativeJobsCompleted!==52||!verification.passed)throw Error('Results incomplete/unverified');
const f=(x,n=8)=>Number(x).toPrecision(n),sci=x=>x.toExponential(3);
const title=c=>`${c.label}, ${c.energy<1?`${c.energy*1000} keV`:`${c.energy} MeV`} ${c.species==='electron'?'e−':'p'}`;
let rows=[];for(const c of v.cases){const a=c.ranks.find(r=>r.n===1),t=a.cof.fullTunes;rows.push(`| ${title(c)} | pass | ${c.expectedUnstable?'rejected: growing modes':'pass'} | ${c.expectedUnstable?'not reached; MATCH rejects':'pass, 256 particles'} | ${t.status==='available'?`${f(t.horizontal_radial,10)} / ${f(t.vertical,10)}`:'unavailable (unstable)'} |`);}
const table=['| Case | COF (1/2 ranks) | MATCH (1/2 ranks) | Matched one-turn (1/2 ranks) | Full Qx / Qy |','|---|---|---|---|---|',...rows].join('\n');
const errors=['| Case | Reference return-position error [m], 1 rank | 2 ranks | Largest MATCH periodic residual, 1/2 ranks |','|---|---:|---:|---:|'];for(const c of v.cases){const ts=c.ranks.map(r=>r.tracking.find(t=>t.referenceOnly===!!c.expectedUnstable));errors.push(`| ${title(c)}${c.expectedUnstable?' (reference-only)':''} | ${sci(ts[0].referenceReturnPositionError_m)} | ${sci(ts[1].referenceReturnPositionError_m)} | ${c.expectedUnstable?'—':sci(Math.max(...c.ranks.map(r=>r.match.diagnostics.periodic_residual)))} |`);}
let maxCovChange=0;for(const c of v.cases.filter(c=>!c.expectedUnstable)){const a=c.ranks[0],b=c.ranks[1];for(let i=0;i<4;i++)for(let j=0;j<4;j++)maxCovChange=Math.max(maxCovChange,Math.abs(a.match.covariance[i][j]-b.match.covariance[i][j]));}
const MPIidentical=v.cases.every(c=>c.MPIcomparison?.maxSectionCoordinateDifference===0&&c.MPIcomparison?.spectraSame&&(!c.expectedUnstable||c.MPIcomparison?.matchCovariancesSame!==false))&&maxCovChange===0;
const build=JSON.parse(fs.readFileSync('provenance.json'));const head=build.pr_head_at_publication||build.pr_published_head;
const tested=`Tested local revision: \`${build.revision}\` in \`~/git/opalx-match\` (Release, Clang 21.1.8, Kokkos OpenMP, one OpenMP thread per MPI rank).`;
const revisionScope=head===build.revision?`The tested revision is the published PR head.`:`Published PR head at reporting: \`${head}\`. The tested local tree is one commit ahead and includes the **unpushed full-circle SYM=1 field-map fix** \`e7d1fe5d4\`. Injector 2's full-azimuth runs depend on that fix. No source push was made as part of this validation; these results must not be attributed solely to the published head.`;
const body=`<!-- native-ring-validation-2026-11-29-e7d1fe5d4 -->
## Native RING validation: COF, MATCH and one-turn tracking

Fresh runs cover all eight curated cases in \`~/git/rings/match-test\`, on **one and two MPI ranks**. All runs use native OPALX, the original input parameters/maps and unchanged numerical acceptance limits.

${tested}

${revisionScope}

${table}

**Summary:** 16/16 standalone COF runs converge. Six cases pass MATCH and complete matched-bunch one-turn tracking on both MPI sizes. Injector 2 at 868.5 and 870 keV converges to unstable periodic orbits; MATCH correctly rejects them, so their matched one-turn entrypoints stop before particle generation/tracking. Separate zero-emittance reference-only runs complete a directed turn at both energies and both MPI sizes; these are not matched-bunch tracking successes.

There are **52 native invocations**: ${verification.successful_processes} exit successfully and ${verification.expected_unstable_mode_stops} stop at the explicit unstable-mode MATCH rejection (COF+MATCH and matched one-turn entrypoints for the two low-energy cases on both MPI sizes). No unexpected process failures were observed.

### Particle and numerical checks

All 12 accepted matched-bunch runs retain **256 finite particles, 256 unique IDs and full signed bunch charge**: −1 fC for the electron examples, +1 pC for the proton examples. The four reference-only runs also retain all 256 particles and charge. Every reported tracking success includes the native \`completed directed turn 1\` termination message and final HDF5 verification.

The reference-error columns measure native Boris transport at each input's supplied TRACK_DT. The COF closure tolerances apply to the independent DOP853 orbit solves.

${errors.join('\n')}

COF residuals satisfy each input's original componentwise position/momentum tolerances. Accepted MATCH covariance residuals remain below the unchanged \`1e-7\` periodic/symplectic limits; no eigenvalue snapping, map modification, or tolerance relaxation was used. ${MPIidentical?'COF solutions/spectra and accepted MATCH covariance matrices are identical across the two MPI sizes.':'MPI outcomes agree; componentwise numerical differences are retained in the validation record.'} The Gaussian sampler deliberately uses \`seed + 100*rank\`, so finite sampled clouds are not expected to match particle-by-particle across MPI sizes.

The HDF5 bunch coordinates are at common time in the moving frame; they are not directly equated with the fixed-section MATCH covariance. These runs verify closure, matching acceptance and one-turn particle transport, not statistical moment convergence or nonlinear long-term stability.

### Model and reproduction scope

Static magnetic RINGs, RF and self fields off; normalized RMS mode emittances \`{2e-6, 7e-6}\` m, without pi. Transverse coordinates are \`(x,px,y,py)\`, positions in metres and mechanical momenta \`p/(mc)\`; OPALX uses x/z horizontal and y vertical. The FFA case is the documented six-cell reconstruction with its supplied support bounds, not a validated physical-aperture model. Injector 2 uses the complete asymmetric map (SYM=1); PSI Ring uses the supplied eight-sector map. No overlap/space-charge validation is claimed.

The cases are integration examples outside \`unit_tests\`; no input-file unit tests were added. COF-only entrypoints for combined setup files were generated only in isolated audit copies by omitting MATCH. Original examples and maps remain byte-identical (SHA-256 checked).

From each case directory:

\`\`\`sh
env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \\
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input cof-match.in --info 4

env OMP_NUM_THREADS=1 OMP_PROC_BIND=false mpiexec -n 1 --oversubscribe --bind-to none \\
  /Users/adelmann/git/opalx-match/build_openmp/src/opalx --input one-turn.in --info 2
\`\`\`

Repeat with \`-n 2\`. At the two unstable Injector 2 energies, use \`one-turn-reference.in\` for the separately labelled reference diagnostic. Input files are local testbed artifacts, not newly added PR files. Logs, exact launch records, input/map/executable hashes, machine-readable results and verification records are retained locally in \`opalx-documents/prs/693/match-694/all-ring-validation-20261129\`.
`;
fs.writeFileSync('PR_COMMENT.md',body);const local=`# All ring example validation\n\n${body.replace(/<!--[^]*?-->\n/,'')}\n\nLocal machine-readable results: [validation.json](${process.cwd()}/validation.json). Verification: [verification.json](${process.cwd()}/verification.json).\n`;fs.writeFileSync('RESULTS.md',local);console.log(`Prepared report: ${v.cases.length} cases; MPI exact equality: ${MPIidentical}; ${body.length} characters.`);
