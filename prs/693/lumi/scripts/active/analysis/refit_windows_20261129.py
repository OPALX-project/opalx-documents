#!/usr/bin/env python3
"""Postprocess existing trajectories only; deterministic cohort, exact NAFF."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import hashlib
import importlib.metadata
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import time
import warnings
import numpy as np
import pandas as pd
import nafflib
from tune_analysis import load_stations, signals, reference_functions

B = Path('/flash/project_465002453/2d5-PRAB-PAPER')
OLD = B / 'analysis/results/naff-full10-20261128'
OUT = B / 'analysis/results/naff-window-extrapolation-20261129'
SIZE = 16384
SEED = 20261129
WINDOWS = [(0, n, 'prefix') for n in [32, 40, 48, 56, 64, 72, 79]]
WINDOWS += [(s, 32, 'sliding') for s in [8, 16, 24, 32, 40, 47]]
FUNCTIONS = None
P0 = None


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fit(z):
    z = z - z.mean(axis=1, keepdims=True)
    n = z.shape[1]
    j = np.arange(n)
    t = j - (n - 1) / 2.
    with warnings.catch_warnings(record=True) as messages:
        warnings.simplefilter('always')
        f = np.array([float(nafflib.tune(row, window_order=2, window_type='hann')) for row in z])
    weighted = z * np.sin(np.pi * j / (n - 1)) ** 4
    denominator = np.sum(abs(weighted), axis=1)
    amplitude = abs(np.sum(weighted * np.exp(-2j * np.pi * f[:, None] * j), axis=1))
    coherence = np.divide(amplitude, denominator, out=np.zeros_like(amplitude), where=denominator > 0)
    phase = -8 * np.sum(np.unwrap(np.angle(z), axis=1) * t, axis=1) / (2 * np.pi * np.sum(t * t))
    q = -8 * f
    valid = np.isfinite(q) & (q > 16. / n) & (q < 4 - 16. / n) & (coherence > .35) & (abs(q - phase) < .05)
    return q, coherence, phase, valid, len(messages)


def case(args):
    mode, eps = args
    then = time.time()
    folder = OLD / mode / ('emittance-' + str(eps))
    tablefile = folder / 'particle-tunes.csv.gz'
    table = pd.read_csv(tablefile)
    chosen = np.sort(np.random.default_rng(SEED).choice(131072, SIZE, replace=False))
    sample = table.loc[table.source_row.isin(chosen)].sort_values('id').reset_index(drop=True)
    assert len(sample) == SIZE and np.array_equal(np.sort(sample.source_row), chosen)
    info = json.loads((folder / 'diagnostics.json').read_text())
    assert info['status'] == 'PASS'
    run = Path(info['run'])
    assert (run / 'COMPLETED').exists()
    records, _ = load_stations(run)
    ids, starts, counts = np.unique(records['id'], return_index=True, return_counts=True)
    selected = np.searchsorted(ids, sample.id)
    assert np.array_equal(ids[selected], sample.id)
    counts = counts[selected]
    assert np.all((counts >= 79) & (counts <= 81))
    starts = starts[selected]
    z = np.zeros((2, SIZE, 81), dtype=np.complex128)
    for n in np.unique(counts):
        indices = np.flatnonzero(counts == n)
        for first in range(0, len(indices), 512):
            loc = indices[first:first + 512]
            block = records[starts[loc, None] + np.arange(n)]
            assert np.all(np.diff(block['time'], axis=1) > 0)
            assert np.all(np.diff(block['station'].astype(int), axis=1) % 8 == 1)
            z[:, loc, :n] = np.stack(signals(block, FUNCTIONS, P0))
    del records
    nw = len(WINDOWS)
    q = np.empty((nw, 2, SIZE))
    coherence = np.empty_like(q)
    phase = np.empty_like(q)
    valid = np.empty_like(q, dtype=bool)
    warning_count = 0
    baseline_q = np.empty((2, SIZE))
    baseline_valid = np.empty((2, SIZE), dtype=bool)
    for n in np.unique(counts):
        loc = np.flatnonzero(counts == n)
        for axis in range(2):
            result = fit(z[axis, loc, :n])
            baseline_q[axis, loc], baseline_valid[axis, loc] = result[0], result[3]
            warning_count += result[4]
    error = float(np.max(abs(baseline_q - sample[['Qx', 'Qy']].to_numpy().T)))
    assert error < 1e-9, error
    assert np.array_equal(baseline_valid, sample[['valid_x', 'valid_y']].to_numpy().T)
    for w, (start, n, kind) in enumerate(WINDOWS):
        for axis in range(2):
            result = fit(z[axis, :, start:start + n])
            q[w, axis], coherence[w, axis], phase[w, axis], valid[w, axis] = result[:4]
            warning_count += result[4]
        print('WINDOW', mode, eps, w, start, n, flush=True)
    target = OUT / (mode + '-' + str(eps) + '.npz')
    np.savez_compressed(target, q=q, coherence=coherence, phase=phase, valid=valid,
                        baseline_q=baseline_q, baseline_valid=baseline_valid,
                        id=sample.id.to_numpy(), source_row=sample.source_row.to_numpy(),
                        s_initial_m=sample.s_initial_m.to_numpy(),
                        Jx_over_eps=sample.Jx_over_eps.to_numpy(), Jy_over_eps=sample.Jy_over_eps.to_numpy(),
                        counts=counts)
    status = dict(mode=mode, emittance=eps, source_run=str(run), source_table_sha256=digest(tablefile),
                  sample_size=SIZE, seed=SEED, full_record_max_error=error,
                  acceptance_matches_saved=True, warnings=warning_count, elapsed_s=time.time()-then,
                  output=target.name, sha256=digest(target))
    print('CASE COMPLETE', json.dumps(status), flush=True)
    return status


def controls():
    # Stationary quasiperiodic signals: finite-record errors without beam evolution.
    rng = np.random.default_rng(SEED)
    t = np.arange(81)[None, :] / 8.
    phi = rng.uniform(0, 2 * np.pi, (256, 1))
    psi = rng.uniform(0, 2 * np.pi, (256, 1))
    qtrue = rng.uniform(2.7, 3.25, (256, 1))
    z = np.exp(-2j * np.pi * qtrue * t + 1j * phi)
    z += .08 * np.exp(2j * np.pi * qtrue * t + 1j * psi)
    z += .04 * np.exp(-2j * np.pi * (qtrue - .25) * t + 1j * psi)
    extracted = np.array([fit(z[:, start:start+n])[0] for start, n, _ in WINDOWS])
    pure = np.exp(-2j * np.pi * qtrue * t + 1j * phi)
    pure_error = max(float(np.max(abs(fit(pure[:, start:start+n])[0]-qtrue[:, 0])))
                     for start, n, _ in WINDOWS)
    assert pure_error < 1e-5, pure_error
    np.savez_compressed(OUT/'stationary-controls.npz', q=extracted, qtrue=qtrue[:, 0])
    return dict(pure_tone_max_error=pure_error, stationary_multitone_signals=256,
                note='Synthetic stationary signals test finite-record artifacts; no beam simulation.')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True, parents=True)
    assert importlib.metadata.version('nafflib') == '2.1.1'
    FUNCTIONS, P0, orbit = reference_functions()
    with ProcessPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(case, [(mode, eps) for mode in ['rf', 'no-rf'] for eps in [50, 70, 90]]))
    control = controls()
    report = dict(status='PASS', source_analysis_job='24092607', slurm_job=os.environ.get('SLURM_JOB_ID'),
                  method='nafflib 2.1.1, Hann order 2; unchanged mean removal, signals, coherence and cuts',
                  windows=[dict(start=s, length=n, kind=k, nominal_turns=n/8.,
                                center_turn=(s+(n-1)/2.)/8., end_turn=(s+n)/8.) for s,n,k in WINDOWS],
                  cases=results, controls=control, script_sha256=digest(Path(__file__)))
    (OUT/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print('PASS', json.dumps(report), flush=True)
