"""Summarize completed physics-gate results; never starts jobs."""
from pathlib import Path
import json
import pandas as pd

base = Path('/flash/project_465002453/2d5-PRAB-PAPER')
out = base / 'analysis/results/rf-60kv-smokes-20261127'
report = json.loads((out / 'diagnostics.json').read_text())
request = json.loads((base / 'analysis/rf-smoke-request-20261127.json').read_text())
assert report['status'] == 'PASS' and request['smoke_gate_status'] == 'PASS'
production = {row['emittance']: row['job'] for row in request['production']}
assert set(production) == {50, 70, 90}
rows = []
for case in report['cases']:
    e = case['emittance']
    r = dict(emittance_pi_mm_mrad=e, smoke_job=case['job'], status=case['status'],
             retained_particles=case['final_particles'], lost_particles=case['lost_particles'],
             sigma_s_initial_m=case['initial_longitudinal']['sigma_s_m'],
             sigma_E_initial_MeV=case['initial_longitudinal']['sigma_E_MeV'],
             sigma_s_turn1_m=case['turn1_longitudinal']['sigma_s_m'],
             sigma_E_turn1_MeV=case['turn1_longitudinal']['sigma_E_MeV'],
             mean_s_turn1_m=case['turn1_longitudinal']['mean_s_m'],
             mean_dE_turn1_MeV=case['turn1_longitudinal']['mean_dE_MeV'],
             wall_s=case['timing']['main_wall_s'],
             wall_s_per_nominal_turn=case['timing']['wall_s_per_turn'],
             production_job=production[e])
    for gap in case['rf_gaps']:
        for name in ['fitted_voltage_kV', 'standard_error_kV', 'phase_mean_rad',
                     'phase_sigma_rad', 'fit_R_squared', 'particles']:
            r['gap%s_%s' % (gap['gap'], name)] = gap[name]
    rows.append(r)
frame = pd.DataFrame(rows)
frame.to_csv(out / 'smoke-summary.csv', index=False)
text = '# Two-gap RF smoke results\n\nAll three smoke physics gates passed; '
text += 'production job IDs below record submission, not completion.\n\n'
text += 'Executable source: `%s`.\n\n' % request['source_head']
text += '131072 macroparticles, 2 MPI ranks / 2 GPUs per case; 1.25-turn smoke and 10-turn production. '
text += 'Two 60 kV gaps, 0.6 MeV rms initial spread, 20 ps nominal step, transverse FFT2D5; longitudinal self-fields off.\n\n'
text += '```csv\n' + frame[['emittance_pi_mm_mrad', 'retained_particles',
    'gap0_fitted_voltage_kV', 'gap1_fitted_voltage_kV', 'sigma_s_turn1_m',
    'sigma_E_turn1_MeV', 'wall_s_per_nominal_turn', 'production_job']].to_csv(index=False) + '```\n\n'
text += 'Gap voltages are ensemble regressions across bracketing probes with transverse SC active, '
text += 'not direct isolated-gap voltage calibrations. Smoke timing includes startup and diagnostic overhead; '
text += 'production timing must be measured separately. These 1.25-turn checks do not establish long-term longitudinal matching.\n\n'
text += 'See `diagnostics.json` for tolerances, provenance and detailed metrics, '
text += '`emittance-*-longitudinal.pdf` for initial/turn-1 phase space, and '
text += '`emittance-*-rf-gaps.pdf` for the two kick fits.\n'
(out / 'README.md').write_text(text)
print(frame.to_string(index=False))
