#!/usr/bin/env python3
"""Matched RF90 scaling: native integrity, elapsed time and per-solve rank diagnostics."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re

import h5py
import numpy as np
import pandas as pd


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def statistics(path):
    text = path.read_text()
    names = re.findall(r'&column\s+name=([^,]+),', text)
    rows = []
    for line in text.splitlines():
        try:
            values = list(map(float, line.split()))
        except ValueError:
            continue
        if len(values) == len(names):
            rows.append(values)
    frame = pd.DataFrame(rows, columns=names)
    assert len(frame) > 0 and np.isfinite(frame.to_numpy()).all()
    assert (frame.numParticles == 131072).all()
    return frame


def main_timer(path):
    values = []
    for line in path.read_text().splitlines():
        match = re.match(r'^mainTimer\.{2,}\s+(\d+)\s+(.+)$', line.strip())
        if match:
            values.append(list(map(float, match[2].split())))
    assert values
    return next((v[0] for v in values if len(v) == 3), values[0][0])


def steady_rate(text):
    points = []
    for clock, step in re.findall(r'(\d\d:\d\d:\d\d) Step\s+(\d+) container', text):
        if int(step) >= 1000:
            h, m, s = map(int, clock.split(':'))
            t = 3600 * h + 60 * m + s
            if points and t < points[-1][1]:
                t += 86400
            points.append((int(step), t))
    if len(points) < 3:
        return None
    x, y = np.array(points, dtype=float).T
    coefficients, covariance = np.polyfit(x, y, 1, cov=True)
    return dict(ms_per_step=float(1000 * coefficients[0]),
                fitted_standard_error_ms_per_step=float(1000 * np.sqrt(covariance[0, 0])),
                samples=len(points), first_step=int(x.min()), last_step=int(x.max()),
                limitation='Regression of integer-second console timestamps; not a fenced GPU solve timer')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--labels', type=Path, required=True)
    args = parser.parse_args()
    data = args.data
    out = Path(__file__).resolve().parent / 'analysis'
    out.mkdir(exist_ok=True)
    provenance = json.loads((data / 'input-provenance.json').read_text())
    source_hashes = (data / 'source.sha256').read_text().splitlines()
    assert source_hashes[-1].split()[0] == '59f4103b4f3f2098222d23edb16f0b11124094813714988cb9c7a718d3d7516f'
    assert sha(Path(__file__).resolve().parent / 'Main.instrumented.cpp') == source_hashes[1].split()[0]
    assert sha(args.labels) == provenance['sources']['emittance-90-source-labels.npz']
    with np.load(args.labels) as z:
        two_rank_rows = np.empty(131072, dtype=int)
        two_rank_rows[z['id'].astype(int)] = z['source_row'].astype(int)
    cases, phases, diagnostics = [], {}, {}
    main_inputs = set()
    for spec in provenance['cases']:
        name, ranks, steps = spec['name'], spec['ranks'], spec['steps']
        run = data / name
        assert (run / 'COMPLETED').exists(), name
        assert sha(run / 'benchmark.in') == spec['input_sha256']
        if steps == 11000:
            main_inputs.add(sha(run / 'benchmark.in'))
        cfg = json.loads((run / 'case.json').read_text())
        assert cfg['macroparticles'] == 131072 and cfg['max_steps'] == steps
        assert cfg['dt_s'] == 2e-11 and cfg['mesh'] == [128, 128, 763]
        stats = statistics(run / 'benchmark.stat')
        with h5py.File(run / 'benchmark.h5', 'r') as f:
            version = str(f.attrs['OPAL_version'])
            assert '5c9f64624' in version, version
            group = f[max(f, key=lambda n: int(n.split('#')[-1]))]
            ids = group['id'][:].astype(int)
            assert np.array_equal(np.sort(ids), np.arange(131072))
            actual_steps = int(np.ravel(group.attrs['GlobalTrackStep'])[0])
            clock = float(np.ravel(group.attrs['TIME'])[0])
            assert actual_steps == steps
            target = steps * cfg['dt_s']
            assert abs(clock - target) <= 8 * np.finfo(float).eps * steps * abs(target)
            rows = ids if ranks == 1 else two_rank_rows[ids]
            order = np.argsort(rows)
            phase = np.array([group[k][:][order] for k in ['x', 'y', 'z', 'px', 'py', 'pz']])
            assert np.isfinite(phase).all()
            phases[name] = phase
        identities = []
        for rank in range(ranks):
            text = (run / f'identity-rank-{rank}.txt').read_text()
            assert f'rank={rank}\n' in text and f'ranks={ranks}\n' in text
            assert 'timer_fences=0\n' in text
            identities.append(text)
        log = (run / 'run.log').read_text()
        stderr = (run / 'run.stderr').read_text()
        assert 'grid 128 x 128 x 763 cells, --2D5BatchSize 128' in log
        assert not re.search(r'MPI_ABORT|hipError|Segmentation|terminate called', log + stderr)
        external = float(re.search(r'^real\s+([\d.]+)', (run / 'wall-time.txt').read_text(), re.M)[1])
        wall = main_timer(run / 'timing.dat')
        cases.append(dict(name=name, ranks=ranks, diagnostics=spec['sample_every'] > 0,
                          steps=steps, particles=131072, final_time_s=clock,
                          main_wall_s=wall, external_srun_wall_s=external,
                          elapsed_ms_per_step=1000 * wall / steps,
                          console_steady=steady_rate(log), identities=identities,
                          native_version=version, final_hdf_sha256=sha(run / 'benchmark.h5'),
                          final_mean_energy_MeV=float(stats.energy.iloc[-1]),
                          final_rms_energy_spread_MeV=float(stats.dE.iloc[-1])))
        csvs = sorted(run.glob('scaling-rank-*.csv'))
        if spec['sample_every'] == 0:
            assert not csvs, 'Elapsed run unexpectedly enabled sampling'
        else:
            assert len(csvs) == ranks
            frame = pd.concat([pd.read_csv(f) for f in csvs], ignore_index=True)
            assert np.isfinite(frame.to_numpy()).all() and (frame.timer_fences == 0).all()
            assert not frame.duplicated(['solve', 'rank']).any()
            expected = [1] + list(range(100, steps + 1, 100))
            for rank in range(ranks):
                assert frame.loc[frame['rank'] == rank, 'solve'].tolist() == expected
            assert (frame.groupby('solve').particles_after.sum() == 131072).all()
            assert (frame.groupby('solve').particles_before.sum() == 131072).all()
            assert (frame.groupby('solve').step.nunique() == 1).all()
            frame['project_ms'] = frame.project_before_ms + frame.project_after_ms
            frame['poisson_ms'] = frame.charge_halo_ms + frame.local_transverse_ms + frame.field_halo_ms
            frame['halo_ms'] = frame.charge_halo_ms + frame.field_halo_ms
            frame['ranks'] = ranks
            diagnostics[ranks] = frame
    assert len(main_inputs) == 1, 'Main matched runs do not have identical input bytes'
    assert set(diagnostics) == {1, 2}
    d2 = diagnostics[2]
    one_clock = diagnostics[1].set_index('solve')[['step', 'time_s']]
    two_clock = d2.loc[d2['rank'] == 0].set_index('solve')[['step', 'time_s']]
    assert one_clock.equals(two_clock), 'Diagnostic samples differ in tracker step or physical time'
    population = d2.pivot(index='solve', columns='rank', values='particles_after')
    fraction = population[0] / 131072
    region = pd.Series('mixed', index=population.index)
    region.loc[fraction >= .99] = 'slab0_interior'
    region.loc[fraction <= .01] = 'slab1_interior'
    shared = fraction.between(.01, .99, inclusive='neither')
    direction = fraction.diff().fillna(fraction.iloc[1] - fraction.iloc[0])
    region.loc[shared & (direction > 0)] = 'seam'
    region.loc[shared & (direction < 0)] = 'half_boundary'
    coverage = dict(region_samples=region.value_counts().to_dict(),
                    max_particle_fraction_per_rank={str(k): float(v) for k, v in (population.max() / 131072).items()},
                    definition='Interior: >=99% particles on one rank. In forward s motion, increasing rank-0 share is the ring seam; decreasing share is the half-ring boundary.')
    planes = d2.pivot(index='solve', columns='rank', values='charged_planes')
    one_planes = diagnostics[1].set_index('solve').charged_planes
    coverage.update(total_samples=len(population),
                    samples_at_least_99percent_particles_on_one_rank=int((population.max(axis=1) >= .99 * 131072).sum()),
                    samples_all_particles_on_one_rank=int((population.max(axis=1) == 131072).sum()),
                    samples_all_charged_planes_on_one_rank=int((planes.max(axis=1) == planes.sum(axis=1)).sum()),
                    max_difference_global_charged_planes=int(abs(one_planes - planes.sum(axis=1)).max()))
    stage_columns = ['project_before_ms', 'project_after_ms', 'project_ms', 'migration_ms',
                     'scatter_ms', 'line_density_ms', 'charge_halo_ms', 'local_transverse_ms',
                     'field_halo_ms', 'halo_ms', 'poisson_ms', 'gather_ms', 'solve_ms']
    maxima, stage_rows = [], []
    for ranks, frame in diagnostics.items():
        frame['region'] = frame.solve.map(region)
        mx = frame.groupby('solve')[stage_columns].max()
        mx['region'] = region
        mx['ranks'] = ranks
        maxima.append(mx.reset_index())
        for label in ['all_samples', 'all_steady'] + sorted(region.unique()):
            selected = mx if label == 'all_samples' else mx.loc[mx.index >= 500]
            if label not in ['all_samples', 'all_steady']:
                selected = selected.loc[selected.region == label]
            if selected.empty:
                continue
            for stage in stage_columns:
                values = selected[stage]
                stage_rows.append(dict(ranks=ranks, region=label, stage=stage,
                                       samples=len(values), mean_ms=float(values.mean()),
                                       median_ms=float(values.median()), p95_ms=float(values.quantile(.95))))
    paired = {}
    reference = phases['elapsed-np1']
    for name, phase in phases.items():
        if name == 'smoke-np2':
            continue
        difference = abs(phase - reference)
        paired[name] = {coordinate: dict(max_abs=float(values.max()), p99_abs=float(np.quantile(values, .99)))
                        for coordinate, values in zip(['x', 'y', 'z', 'px', 'py', 'pz'], difference)}
    stage_table = pd.DataFrame(stage_rows)
    stage_table.to_csv(out / 'max-rank-stage-summary.csv', index=False)
    pd.concat(diagnostics.values()).to_csv(out / 'sampled-per-rank.csv', index=False)
    pd.concat(maxima).to_csv(out / 'sampled-max-rank.csv', index=False)
    change = (d2.particles_after - d2.particles_before).abs().groupby(d2.solve).sum() / 2
    max_two = next(m for m in maxima if m.ranks.iloc[0] == 2).set_index('solve')
    conditional_rows = []
    for changed in [False, True]:
        selected = max_two.loc[(max_two.index >= 500) & ((change > 0) == changed)]
        for stage in ['migration_ms', 'halo_ms', 'local_transverse_ms', 'solve_ms']:
            conditional_rows.append(dict(nonzero_net_population_change=changed, stage=stage,
                                         samples=len(selected), mean_ms=float(selected[stage].mean()),
                                         median_ms=float(selected[stage].median())))
    pd.DataFrame(conditional_rows).to_csv(out / 'net-ownership-change-summary.csv', index=False)
    elapsed = pd.DataFrame([{k: c[k] for k in ['name', 'ranks', 'steps', 'diagnostics',
                            'main_wall_s', 'external_srun_wall_s', 'elapsed_ms_per_step']} for c in cases])
    elapsed.to_csv(out / 'elapsed-summary.csv', index=False)
    main_elapsed = {c['ranks']: c for c in cases if c['name'].startswith('elapsed-')}
    ratio = main_elapsed[2]['main_wall_s'] / main_elapsed[1]['main_wall_s']
    result = dict(status='PASS', source_head='5c9f64624b302da4205a5e47bc02c6c6273cf5a1',
                  ippl_head='4f6530cced0d1319bd7397a148c707bbff7f778e',
                  ippl_patched_header_sha256='59f4103b4f3f2098222d23edb16f0b11124094813714988cb9c7a718d3d7516f',
                  executable_sha256=(data / 'binary.sha256').read_text().split()[0],
                  diagnostic_source_sha256=(data / 'source.sha256').read_text().split()[0],
                  elapsed_two_over_one_ratio=ratio, elapsed_speedup_one_over_two=1 / ratio,
                  cases=cases, coverage=coverage, paired_phase_differences_vs_elapsed_np1=paired,
                  net_ownership_change=conditional_rows,
                  timing_notes=['Elapsed runs have diagnostic sampling off and IPPL timer fences off.',
                                'Diagnostic stage times use local pre/post Kokkos fences; same binary.',
                                'Each max-rank stage statistic takes the per-solve maximum BEFORE averaging.',
                                'First 500 solve calls excluded from steady diagnostic summaries; raw data retained.',
                                'Local transverse includes active-slice work, pack/unpack, FFT plans and transforms.',
                                'Sum of max-rank stages is not the max-rank total or end-to-end critical path.',
                                'One elapsed run per GPU count; no statistical replication/error bar for elapsed scaling.',
                                'Both GPU counts share MPICH_GPU_IPC_ENABLED=0; no alternative IPC setting benchmarked.'])
    (out / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    assert sha(Path(__file__).resolve().parent / 'FFT2D5Algorithm.instrumented.cpp') == result['diagnostic_source_sha256']
    os.environ.setdefault('MPLCONFIGDIR', str(out / 'mpl-cache'))
    (out / 'xdg-cache').mkdir(exist_ok=True)
    os.environ.setdefault('XDG_CACHE_HOME', str(out / 'xdg-cache'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 10, 'savefig.dpi': 300})
    fig, axes = plt.subplots(3, 1, figsize=(7.0, 8.0), sharex=True, layout='constrained')
    for rank, color in [(0, '#0072b2'), (1, '#d55e00')]:
        part = d2.loc[d2['rank'] == rank]
        axes[0].plot(part.solve, part.particles_after / 1000, color=color, label=f'Rank {rank}')
        axes[1].plot(part.solve, part.charged_planes, color=color, label=f'Rank {rank}')
    one = diagnostics[1]
    axes[1].plot(one.solve, one.charged_planes, '--', color='0.3', label='One GPU')
    for ranks, color in [(1, '#009e73'), (2, '#cc79a7')]:
        mx = next(m for m in maxima if m.ranks.iloc[0] == ranks)
        mx = mx.loc[mx.solve >= 500]
        axes[2].plot(mx.solve, mx.solve_ms, color=color, label=f'{ranks} GPU solve, max rank')
    axes[0].set_ylabel('Particles [thousands]')
    axes[1].set_ylabel('Charged owned planes')
    axes[2].set(ylabel='Steady diagnostic solve [ms]', xlabel='Sampled solver call')
    for ax in axes:
        ax.legend(frameon=False, fontsize=8)
        ax.grid(alpha=.15, linewidth=.5)
    fig.savefig(out / 'scaling-diagnostics.png')
    plt.close(fig)
    print(elapsed.to_string(index=False))
    print(stage_table.loc[(stage_table.region == 'all_steady') & stage_table.stage.isin(
        ['project_ms', 'migration_ms', 'halo_ms', 'local_transverse_ms', 'poisson_ms', 'solve_ms'])].to_string(index=False))
    print('Coverage:', coverage)


if __name__ == '__main__':
    main()
