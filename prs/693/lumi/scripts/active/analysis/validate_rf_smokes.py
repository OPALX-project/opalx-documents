#!/usr/bin/env python3
"""Physics gate for the three finite-spread, two-gap KV smokes.

Reads completed output only. An explicit --submit-production is required to
submit jobs, and only after all three cases and immutable-input checks pass.
Engineering smoke tolerances below detect gross RF/beam failures; they do not
establish long-term matching or mesh/time-step convergence.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import traceback
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/prab-rf-smoke-mpl')
import h5py
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import linregress

MASS_MEV = 938.2720813
C = 299792458.
BETA = np.sqrt(1 - (MASS_MEV / (MASS_MEV + 300.)) ** 2)
FIELDS = ['id', 'time', 'x', 'y', 'z', 'px', 'py', 'pz']
TOLERANCES = dict(phase_mean_abs_rad=.05, phase_sigma_rad=[.06, .22],
                  sigma_E_MeV=[.54, .66], sigma_s_m=[1.35, 1.65],
                  fitted_voltage_kV=[51., 69.], centroid_E_abs_MeV=.03,
                  centroid_s_abs_m=.10, voltage_standard_error_max_kV=1.)


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def immutable(base, request):
    assert digest(request['executable']) == request['binary_sha256'], 'executable changed'
    for name, expected in request['inputs'].items():
        assert digest(base / name) == expected, 'input changed: ' + name
    for name, expected in request.get('workflow_sha256', {}).items():
        assert digest(base / 'analysis' / name) == expected, 'workflow changed: ' + name


def probes(path):
    """Read all probe chunks, never assuming HDF5 lexical order is time order."""
    blocks = []
    with h5py.File(str(path), 'r') as f:
        for group in f.values():
            frame = pd.DataFrame({key: group[key][:] for key in FIELDS})
            assert np.isfinite(frame.to_numpy()).all(), str(path)
            frame['E_MeV'] = MASS_MEV * np.expm1(.5 * np.log1p(
                frame.px ** 2 + frame.py ** 2 + frame.pz ** 2))
            blocks.append(frame)
    assert blocks, str(path)
    return pd.concat(blocks, ignore_index=True).sort_values(['id', 'time'])


def bracket(before, center, after):
    """One complete first interval per ID, including particles initially ahead.

    searchsorted on per-ID time arrays avoids pairing a leading particle's
    early downstream crossing with its next upstream crossing.
    """
    b = before.groupby('id', sort=True).first().reset_index()
    def following(events, anchor, suffix):
        event = events[['id', 'time', 'E_MeV']].to_records(index=False)
        index = np.searchsorted(event[['id', 'time']],
            np.rec.fromarrays([anchor.id.to_numpy(), anchor.time.to_numpy()],
                              names=['id', 'time']), side='right')
        assert np.all(index < len(event)), 'missing downstream event'
        chosen = event[index]
        assert np.array_equal(chosen.id, anchor.id), 'missing downstream ID'
        return pd.DataFrame(dict(id=chosen.id, **{
            'time_' + suffix: chosen.time, 'E_' + suffix: chosen.E_MeV}))
    c = following(center, b, 'center')
    a = following(after, b, 'after')
    result = b[['id', 'time', 'E_MeV']].merge(c, on='id').merge(a, on='id')
    assert ((result.time < result.time_center) &
            (result.time_center < result.time_after)).all(), 'RF center not bracketed'
    return result


def moments(s, de):
    return dict(n=len(s), mean_s_m=float(np.mean(s)), sigma_s_m=float(np.std(s)),
                mean_dE_MeV=float(np.mean(de)), sigma_E_MeV=float(np.std(de)),
                correlation_s_E=float(np.corrcoef(s, de)[0, 1]),
                max_abs_dE_MeV=float(np.max(np.abs(de))))


def check_range(value, limits, name):
    assert limits[0] <= value <= limits[1], (name, value, limits)


def stats(path):
    text = path.read_text()
    columns = re.findall(r'&column\s+(.*?)&end', text, re.S)
    names = [re.search(r'name\s*=\s*([^,\s]+)', c)[1].strip('"') for c in columns]
    # OPALX ASCII SDDS: data header, number of parameters, then numeric rows.
    end = re.search(r'&data\s+.*?&end', text, re.S).end()
    lines = text[end:].strip().splitlines()
    rows = []
    for line in lines:
        fields = line.split()
        if len(fields) != len(names):
            continue
        try:
            rows.append([float(x) for x in fields])
        except ValueError:
            continue
    frame = pd.DataFrame(rows, columns=names)
    assert len(frame) > 0 and np.isfinite(frame.to_numpy()).all()
    assert (frame.numParticles == 131072).all(), 'particle loss in stats'
    return dict(rows=len(frame), minimum_particles=int(frame.numParticles.min()),
                maximum_particles=int(frame.numParticles.max()))


def case_check(base, job, out):
    e = job['emittance']
    run = base / ('emittance-%s/outputs/smok-%s' % (e, job['job']))
    assert (run / 'COMPLETED').exists(), 'smoke not completed: ' + str(run)
    case = json.loads((run / 'case.json').read_text())
    assert case['macroparticles'] == 131072 and case['max_steps'] == 22854
    request = json.loads((base / 'analysis/rf-smoke-request-20261127.json').read_text())
    assert (run / 'binary.sha256').read_text().split()[0] == request['binary_sha256']
    actual_executable = Path((run / 'executable-path.txt').read_text().strip())
    assert actual_executable.resolve() == Path(request['executable']).resolve(), 'executable target differs'
    snap = run / 'input-snapshot'
    subprocess.run(['sha256sum', '--check', 'SHA256SUMS'], cwd=str(snap),
                   check=True, stdout=subprocess.DEVNULL)
    for source, copied in [('lattice.in', 'lattice.in'),
                           ('emittance-%s-particles.dat' % e, 'emittance-%s-particles.dat' % e),
                           ('emittance-%s/emittance-%s-smok.in' % (e, e), 'benchmark.in'),
                           ('emittance-%s/emittance-%s-smok.json' % (e, e), 'case.json'),
                           ('emittance-%s/reference-path.dat' % e, 'reference-path.dat'),
                           ('analysis/emittance-%s-source-labels.npz' % e,
                            'emittance-%s-source-labels.npz' % e)]:
        assert digest(snap / copied) == request['inputs'][source], source
    n = case['macroparticles']
    with np.load(str(snap / ('emittance-%s-source-labels.npz' % e))) as labels:
        initial = pd.DataFrame({k: labels[k] for k in
                                ['id', 's_initial_m', 'delta_E_initial_MeV']})
    expected_ids = np.sort(initial.id)
    with h5py.File(str(run / 'benchmark.h5'), 'r') as f:
        g = f[max(f, key=lambda k: int(k.split('#')[-1]))]
        final_ids = g['id'][:]
        assert len(final_ids) == n and np.array_equal(np.sort(final_ids), expected_ids)
        for key in FIELDS[2:]:
            assert np.isfinite(g[key][:]).all(), 'nonfinite final: ' + key
        final_time = float(np.ravel(g.attrs['TIME'])[0])
        assert abs(final_time - case['dt_s'] * case['max_steps']) < 1.1 * case['dt_s']
    result = dict(emittance=e, job=job['job'], run=str(run), status='PASS',
                  final_particles=n, lost_particles=0, final_time_s=final_time,
                  stats=stats(run / 'benchmark.stat'))
    standard = {}
    coverage = {}
    for k in range(8):
        standard[k] = probes(run / ('station-%s.h5' % k))
        assert np.array_equal(np.sort(standard[k].id.unique()), expected_ids), 'station missing IDs'
        coverage[str(k)] = len(standard[k])
    result['station_crossings'] = coverage
    rf = case['rf']
    period = 1. / rf['frequency_Hz']
    station = standard[0].copy()
    station['turn'] = np.rint(station.time / period).astype(int)
    common = station.loc[station.turn == 1].copy()
    assert len(common) == n and np.array_equal(np.sort(common.id), expected_ids), 'incomplete common turn'
    common['s_m'] = -BETA * C * (common.time - period)
    common['dE_MeV'] = common.E_MeV - 300.
    source_moments = moments(initial.s_initial_m, initial.delta_E_initial_MeV)
    final_moments = moments(common.s_m, common.dE_MeV)
    result['initial_longitudinal'] = source_moments
    result['turn1_longitudinal'] = final_moments
    check_range(final_moments['sigma_s_m'], TOLERANCES['sigma_s_m'], 'sigma_s')
    check_range(final_moments['sigma_E_MeV'], TOLERANCES['sigma_E_MeV'], 'sigma_E')
    assert abs(final_moments['mean_s_m']) < TOLERANCES['centroid_s_abs_m']
    assert abs(final_moments['mean_dE_MeV']) < TOLERANCES['centroid_E_abs_MeV']
    common[['id', 'turn', 's_m', 'dE_MeV']].to_csv(out / ('emittance-%s-turn1.csv.gz' % e), index=False)
    fig, ax = plt.subplots(1, 3, figsize=(11.8, 3.6), constrained_layout=True)
    ax[0].hexbin(initial.s_initial_m, initial.delta_E_initial_MeV,
                 gridsize=90, mincnt=1, bins='log', cmap='viridis', rasterized=True)
    ax[0].set(title='Initial distribution', xlabel='s [m]', ylabel=r'$\Delta E$ [MeV]')
    im = ax[1].hexbin(common.s_m, common.dE_MeV, gridsize=90, mincnt=1,
                       bins='log', cmap='viridis', rasterized=True)
    ax[1].set(title='Common station, turn 1', xlabel='s [m]', ylabel=r'$\Delta E$ [MeV]')
    for axis in ax[:2]:
        axis.set(xlim=(-6.2, 6.2), ylim=(-2.5, 2.5))
    fig.colorbar(im, ax=ax[1], label='Particles per bin', shrink=.8)
    ax[2].hist(initial.s_initial_m, bins=80, density=True, histtype='step', label='Initial')
    ax[2].hist(common.s_m, bins=80, density=True, histtype='step', label='Turn 1')
    ax[2].set(xlabel='s [m]', ylabel='Normalized line density [1/m]')
    ax[2].legend(frameon=False)
    fig.suptitle(r'OPALX: %s $\pi$ mm mrad, 131072 particles' % e)
    for ext in ['png', 'pdf']:
        fig.savefig(out / ('emittance-%s-longitudinal.%s' % (e, ext)))
    plt.close(fig)
    result['rf_gaps'] = []
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.8), constrained_layout=True)
    for j, before_station in enumerate([0, 4]):
        center = probes(run / ('rf-gap-%s.h5' % j))
        assert np.array_equal(np.sort(center.id.unique()), expected_ids), 'RF gap missing IDs'
        before = standard[before_station]
        if j == 0:
            # Initially leading particles miss the t~0 station-0 crossing.
            # Use turn 1 for EVERY particle, rather than mixing leading turn 1
            # and trailing turn 0. Different SC work on those two passes could
            # otherwise masquerade as an odd RF kick versus longitudinal phase.
            before = before.loc[np.rint(before.time / period).astype(int) == 1]
        block = bracket(before, center, standard[before_station + 1])
        assert len(block) == n
        phase = np.angle(np.exp(1j * (2 * np.pi * rf['frequency_Hz'] * block.time_center
                                      + rf['phase_offsets_rad'][j])))
        phase_mean = float(np.angle(np.mean(np.exp(1j * phase))))
        phase_sigma = float(np.std(np.angle(np.exp(1j * (phase - phase_mean)))))
        kick = block.E_after - block.E_MeV
        fit = linregress(np.sin(phase), kick)
        estimated_kv = float(1000 * fit.slope)
        gap = dict(gap=j, crossings=len(center), particles=n,
                   phase_mean_rad=phase_mean, phase_sigma_rad=phase_sigma,
                   fitted_voltage_kV=estimated_kv, standard_error_kV=float(1000 * fit.stderr),
                   mean_interval_work_keV=float(1000 * fit.intercept),
                   fit_R_squared=float(fit.rvalue ** 2),
                   interval_stations=[before_station, before_station + 1],
                   upstream_reference_turn=1 if j == 0 else 0,
                   interval_time_order_verified=True)
        result['rf_gaps'].append(gap)
        assert abs(phase_mean) < TOLERANCES['phase_mean_abs_rad'], gap
        check_range(phase_sigma, TOLERANCES['phase_sigma_rad'], 'RF phase sigma')
        check_range(estimated_kv, TOLERANCES['fitted_voltage_kV'], 'RF voltage')
        assert 1000 * fit.stderr < TOLERANCES['voltage_standard_error_max_kV'], gap
        ax[j].hexbin(phase, 1000 * kick, gridsize=80, mincnt=1, bins='log',
                      cmap='viridis', rasterized=True)
        x = np.linspace(phase.min(), phase.max(), 200)
        ax[j].plot(x, 60 * np.sin(x) + 1000 * fit.intercept, '--',
                   color='#e04b27', lw=1.4, label='60 kV + fitted offset')
        ax[j].set(title='Gap %s: %.2f +/- %.2f kV' % (j, estimated_kv, 1000 * fit.stderr),
                   xlabel='Phase at gap center [rad]', ylabel='Bracket energy gain [keV]')
        ax[j].legend(frameon=False, fontsize=8)
    fig.suptitle(r'OPALX: %s $\pi$ mm mrad; transverse SC remains active' % e)
    for ext in ['png', 'pdf']:
        fig.savefig(out / ('emittance-%s-rf-gaps.%s' % (e, ext)))
    plt.close(fig)
    from read_timing import read_run_timing
    result['timing'] = read_run_timing(run)
    (out / ('emittance-%s-summary.json' % e)).write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=Path('/flash/project_465002453/2d5-PRAB-PAPER'))
    parser.add_argument('--submit-production', action='store_true')
    args = parser.parse_args()
    base = args.base
    request_path = base / 'analysis/rf-smoke-request-20261127.json'
    request = json.loads(request_path.read_text())
    out = base / 'analysis/results/rf-60kv-smokes-20261127'
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 10,
                         'pdf.fonttype': 42, 'savefig.dpi': 300})
    report = dict(status='FAIL', tolerance_scope='Engineering smoke gates, not convergence or long-term matching',
                   tolerances=TOLERANCES, cases=[],
                   limitations=['1.25 turns tests short-term RF operation and phase space, not long-term matching',
                                'RF voltage fitted across 45-degree intervals with transverse SC work and probe interpolation',
                                'Longitudinal self-fields disabled; not a full Zhou reproduction',
                                'Grid is 128 x 128 x 763 over full ring, approximately 128 cells across 12 m bunch'])
    try:
        immutable(base, request)
        assert len(request['smokes']) == 3 and {j['emittance'] for j in request['smokes']} == {50, 70, 90}
        for job in request['smokes']:
            try:
                result = case_check(base, job, out)
            except Exception as exc:
                result = dict(emittance=job['emittance'], job=job['job'],
                              status='FAIL', failure=repr(exc), traceback=traceback.format_exc())
            report['cases'].append(result)
            print(json.dumps(result, indent=2), flush=True)
        assert all(c['status'] == 'PASS' for c in report['cases']), 'one or more smoke diagnostics failed'
        immutable(base, request)
        report['status'] = 'PASS'
        report['completed_UTC'] = datetime.datetime.utcnow().isoformat() + 'Z'
        (out / 'diagnostics.json').write_text(json.dumps(report, indent=2) + '\n')
    except Exception as exc:
        report['failure'] = repr(exc)
        (out / 'diagnostics.json').write_text(json.dumps(report, indent=2) + '\n')
        raise
    if args.submit_production:
        # Atomic create is a durable no-duplicate latch. A partial submission is
        # recorded after each job; a retry must inspect the request and latch.
        with (out / 'PRODUCTION_SUBMISSION_STARTED').open('x') as f:
            f.write(report['completed_UTC'] + '\n')
        request = json.loads(request_path.read_text())
        assert not request['production'], 'production already submitted'
        immutable(base, request)
        request['smoke_diagnostics'] = str(out / 'diagnostics.json')
        request['smoke_gate_status'] = 'PASS'
        request_path.write_text(json.dumps(request, indent=2) + '\n')
        for e in [50, 70, 90]:
            case = base / ('emittance-%s' % e)
            job = subprocess.check_output([
                'sbatch', '--parsable', '--job-name=pr693-rf-%s-prod' % e,
                '--chdir=' + str(case), '--output=' + str(case / 'logs/%j.log'),
                str(base / 'analysis/run_rf.sbatch'), str(e), 'prod'],
                universal_newlines=True).strip().split(';')[0]
            request['production'].append(dict(emittance=e, job=job))
            request_path.write_text(json.dumps(request, indent=2) + '\n')
            print('PRODUCTION', e, job, flush=True)


if __name__ == '__main__':
    main()
