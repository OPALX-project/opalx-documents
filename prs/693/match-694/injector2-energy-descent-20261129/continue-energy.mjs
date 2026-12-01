// Native OPALX energy continuation. Analysis runner; never installed in match-test.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const directory = path.dirname(new URL(import.meta.url).pathname);
const source = '/Users/adelmann/git/rings/match-test/injector2-5mev';
const executable = '/Users/adelmann/git/opalx-match/build_openmp/src/opalx';
const original = fs.readFileSync(path.join(source, 'setup.in'), 'utf8');
const state = { goalMeV: 0.87, accepted: [], attempts: [], completed: false };
const momentum = energy => Math.sqrt((1 + energy / 938.27208816) ** 2 - 1);
let current;
function save() {
    fs.writeFileSync(path.join(directory, 'continuation.json'), JSON.stringify(state, null, 2) + '\n');
}
function trial(energy) {
    if (state.attempts.length >= 60) throw new Error('Continuation attempt limit reached');
    const name = `e${(energy * 1000).toFixed(4).replace('.', 'p')}-keV-${state.attempts.length + 1}`;
    const target = path.join(directory, 'runs', name);
    fs.mkdirSync(target);
    for (const file of ['lattice.in', 'cof-match.in', 'one-turn.in']) {
        fs.copyFileSync(path.join(source, file), path.join(target, file));
    }
    let x = 0, px = -0.02382479724822353;
    if (current) {
        const ratio = momentum(energy) / momentum(current.energyMeV);
        // Scale the seed only. The field map and its physical pose are fixed.
        x = (0.865 + current.coordinates[0]) * ratio - 0.865;
        px = current.coordinates[1] * ratio;
    }
    const setup = original
        .replace('// PSI Injector 2, 5 MeV protons:', `// PSI Injector 2, ${energy} MeV protons:`)
        .replace('REAL EKIN_MEV=5.0;', `REAL EKIN_MEV=${energy.toPrecision(17)};`)
        .replace('X=0, PX=-0.02382479724822353, Y=0, PY=0,',
                 `X=${x.toPrecision(17)}, PX=${px.toPrecision(17)}, Y=0, PY=0,`);
    fs.writeFileSync(path.join(target, 'setup.in'), setup);
    const log = fs.openSync(path.join(target, 'cof-match.log'), 'w');
    const start = Date.now();
    const process = spawnSync('/opt/homebrew/bin/mpiexec', [
        '-n', '1', '--oversubscribe', '--bind-to', 'none', executable,
        '--input', 'cof-match.in', '--info', '4'
    ], { cwd: target, env: { ...globalThis.process.env, OMP_NUM_THREADS: '1', OMP_PROC_BIND: 'false' },
         stdio: ['ignore', log, log], timeout: 180000 });
    fs.closeSync(log);
    const record = { energyMeV: energy, directory: target, seed: [x, px],
                     exitCode: process.status, signal: process.signal,
                     wallTime_s: (Date.now() - start) / 1000 };
    if (process.error) record.processError = process.error.message;
    const file = path.join(target, 'cof.json');
    if (fs.existsSync(file)) {
        const orbit = JSON.parse(fs.readFileSync(file)).orbits[0];
        if (orbit.solver.status === 'converged') {
            record.cof = 'converged';
            record.coordinates = orbit.solution.section_coordinates;
            record.closure = orbit.solution.closure_residual;
            record.stability = orbit.optics.stability;
            record.eigenvalues = orbit.optics.eigenvalues;
            record.fullTunes = orbit.optics.full_tunes;
            const match = path.join(target, 'matched.json');
            record.match = fs.existsSync(match) ? 'passed' : 'rejected';
            if (fs.existsSync(match)) record.diagnostics = JSON.parse(fs.readFileSync(match)).diagnostics;
            current = record;
            state.accepted.push(record);
        }
    }
    state.attempts.push(record);
    save();
    console.log(JSON.stringify({ energyMeV: energy, cof: record.cof || 'failed',
        match: record.match, stability: record.stability, coordinates: record.coordinates,
        eigenvalues: record.eigenvalues, fullTunes: record.fullTunes,
        wallTime_s: record.wallTime_s }));
    return record.cof === 'converged';
}
function reach(energy, depth = 0) {
    if (trial(energy)) return true;
    if (!current || depth >= 8 || current.energyMeV - energy < 0.001) return false;
    const middle = 0.5 * (current.energyMeV + energy);
    return reach(middle, depth + 1) && reach(energy, depth + 1);
}
try {
    const energies = [5, 4.5, 4, 3.5, 3, 2.5, 2, 1.75, 1.5, 1.25, 1.1, 1,
                      0.95, 0.9, 0.885, 0.875, 0.87];
    for (const energy of energies) {
        if (!reach(energy)) {
            state.stopReason = `COF continuation failed before reaching ${energy} MeV`;
            break;
        }
    }
    state.completed = current?.energyMeV === 0.87;
    state.finalMatch = current?.match;
    save();
    console.log('CONTINUATION_RESULT', JSON.stringify({ completed: state.completed,
        energyMeV: current?.energyMeV, match: current?.match, stopReason: state.stopReason }));
} catch (error) {
    state.stopReason = error.message;
    save();
    throw error;
}
