// Collect the reproducible CTest diagnostics without Python or input-file runs.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const output = path.dirname(fileURLToPath(import.meta.url));
const checkout = '/Users/adelmann/git/opalx-match';
const baseline = 'e7d1fe5d452c5335e8b514a463ac9b6beb00acc8';
const previous = path.join(output, '../dba-kv-tune-depression');
const read = file => fs.readFileSync(path.join(output, file), 'utf8');
const write = (file, text) => fs.writeFileSync(path.join(output, file), text);
const hash = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const requireCondition = (condition, message) => { if (!condition) throw Error(message); };
const git = args => execFileSync('git', args, {cwd: checkout, encoding: 'utf8'});

const referenceLines = fs.readFileSync(path.join(previous, 'reference-2p5mm.csv'), 'utf8').trim().split('\n');
const keys = referenceLines[0].split(',');
const reference = referenceLines.slice(1).map(line => Object.fromEntries(line.split(',').map(
    (value, i) => [keys[i], Number(value)]))).find(row => row.current_A === 1000);
const focused = read('focused-final.log');
const unique = (pattern, make, key) => {
    const values = new Map();
    for (const match of focused.matchAll(pattern)) {
        const value = make(match);
        if (values.has(value[key])) requireCondition(
            JSON.stringify(values.get(value[key])) === JSON.stringify(value), 'MPI diagnostic mismatch');
        values.set(value[key], value);
    }
    return [...values.values()];
};
const rows = unique(/^\d+: DBA_KV NS=(\d+) covariance_error=(\S+) Qx=(\S+) Qy=(\S+)/gm,
    m => ({ns: +m[1], covarianceError: +m[2], qx: +m[3], qy: +m[4]}), 'ns');
requireCondition(rows.length === 5, 'Missing NS scan');
write('comparison.csv', 'NS,Qx,Qy,covariance_error,abs_dQx,abs_dQy\n' + rows.map(row =>
    [row.ns, row.qx, row.qy, row.covarianceError, Math.abs(row.qx-reference.Qx),
     Math.abs(row.qy-reference.Qy)].join(',')).join('\n') + '\n');
const changes = unique(/^\d+: DBA_KV_REFINEMENT level=(\d+) change=(\S+)/gm,
    m => ({ns: 2**(+m[1]-1), change: +m[2]}), 'ns');
for (let i = 0; i < changes.length-1; ++i) {
    changes[i].ratio = changes[i].change/changes[i+1].change;
    changes[i].order = Math.log2(changes[i].ratio);
}
write('refinement.csv', 'NS,change,ratio,order\n' + changes.map(row =>
    [row.ns, row.change, row.ratio ?? '', row.order ?? ''].join(',')).join('\n') + '\n');
const lengths = unique(/^\d+: DBA_KV_FINITE sigma_z=(\S+) error=(\S+)/gm,
    m => ({sigmaZ: +m[1], error: +m[2]}), 'sigmaZ');
write('finite-length.csv', 'sigma_z_m,covariance_error\n' + lengths.map(row =>
    [row.sigmaZ, row.error].join(',')).join('\n') + '\n');
write('comparison.json', JSON.stringify({current_A: 1000, sigmaZ_m: .1, reference, rows, changes, lengths}, null, 2) + '\n');

const before = JSON.parse(read('tested-source-sha256.json'));
const after = Object.fromEntries(Object.keys(before).map(file => [file, hash(path.join(checkout, file))]));
requireCondition(JSON.stringify(before) === JSON.stringify(after), 'Source changed during validation');
const inventory = JSON.parse(read('test-inventory.json'));
const ranks = test => { const i = test.command.indexOf('-n'); return i < 0 ? 1 : +test.command[i+1]; };
const xml = read('ctest-all.xml');
const count = attribute => +xml.match(new RegExp('\\b' + attribute + '="(\\d+)"'))[1];
requireCondition(count('tests') === inventory.tests.length && count('failures') === 0 &&
    count('skipped') === 0 && count('disabled') === 0, 'Incomplete or failed full suite');
const previousProvenance = JSON.parse(fs.readFileSync(path.join(previous, 'provenance.json'), 'utf8'));
const inputFiles = ['setup.in','lattice.in','cof-match.in','one-turn.in'].map(file =>
    path.join('/Users/adelmann/git/rings/match-test/dba', file));
for (const file of inputFiles) requireCondition(hash(file) === previousProvenance.files[file], 'DBA input changed');
let patch = git(['diff', baseline, '--', ...Object.keys(before)]);
if (!git(['ls-files', '--', 'unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp']).trim()) {
    try { patch += git(['diff', '--no-index', '--', '/dev/null', 'unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp']); }
    catch (error) { requireCondition(error.status === 1, 'Cannot collect new-file diff'); patch += error.stdout; }
}
write('review.patch', patch);
const publicationFile = path.join(output, 'publication.json');
const publication = fs.existsSync(publicationFile) ? JSON.parse(fs.readFileSync(publicationFile, 'utf8')) : null;
const conditionalSkips = [...new Set([...xml.matchAll(/\[\s*SKIPPED\s*\]\s+([A-Za-z_][\w]*\.[A-Za-z_][\w]*)/g)].map(m => m[1]))];
const result = {
    head: git(['rev-parse', 'HEAD']).trim(), branch: git(['branch', '--show-current']).trim(),
    status: publication ? 'committed_pushed_issue_updated' : 'validated_uncommitted',
    testedBaseline: baseline, sourceUnchangedDuringTests: true, dbaInputsUnchanged: true,
    ctest: {targets: count('tests'), failures: count('failures'), skipped: count('skipped'),
        multiRankTargets: inventory.tests.filter(test => ranks(test) > 1).map(test => ({name: test.name, ranks: ranks(test)})),
        conditionalGTestSkips: conditionalSkips,
        elapsedSeconds: +read('ctest-all.log').match(/Total Test time \(real\) =\s*([\d.]+)/)[1]},
    compilerWarnings: (read('build-all.log').match(/warning:/g) ?? []).length,
    doxygenWarnings: fs.readFileSync(path.join(checkout, 'build_openmp/tps-doxygen-warnings.log'), 'utf8').trim(),
    compiler: execFileSync('/opt/homebrew/opt/llvm@21/bin/clang++', ['--version'], {encoding:'utf8'}).trim(),
    sourceSha256: after, inputSha256: Object.fromEntries(inputFiles.map(file => [file, hash(file)])),
    comparisonScope: 'One native DBA cell; coasting-limit six-cell transverse block phase equivalents, not a periodic 6D bunch MATCH',
    overlappingElements: 'deferred; no guard changes',
    commands: {build:'cmake --build build_openmp -j 6', tests:'OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8', docs:'cmake --build build_openmp --target tps_docs'}
};
requireCondition(result.head === baseline || result.head === publication?.commit, 'HEAD changed');
write('result.json', JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({targets: result.ctest.targets, multiRankTargets: result.ctest.multiRankTargets.length,
    failures: result.ctest.failures, skipped: result.ctest.skipped, sourceUnchanged: true,
    dbaInputsUnchanged: true, compilerWarnings: result.compilerWarnings, doxygenWarnings: result.doxygenWarnings}));
