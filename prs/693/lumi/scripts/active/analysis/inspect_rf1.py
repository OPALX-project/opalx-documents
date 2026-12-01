"""Early RF1 operational read, only after its entire bracket has passed.

No production submission and no pass decision for the full smoke. The three
files read have no further crossings inside the 1.25-turn smoke interval.
"""
from pathlib import Path
import json
import numpy as np
from scipy.stats import linregress
from validate_rf_smokes import probes, bracket

base = Path('/flash/project_465002453/2d5-PRAB-PAPER')
request = json.loads((base / 'analysis/rf-smoke-request-20261127.json').read_text())
rows = []
for job in request['smokes']:
    e = job['emittance']
    run = base / ('emittance-%s/outputs/smok-%s' % (e, job['job']))
    last_stat = (run / 'benchmark.stat').read_text().splitlines()[-1].split()
    assert float(last_stat[0]) > 275., 'wait for whole gap-1 bracket to finish'
    case = json.loads((run / 'case.json').read_text())
    b, c, a = [probes(run / name) for name in
               ['station-4.h5', 'rf-gap-1.h5', 'station-5.h5']]
    for frame in [b, c, a]:
        assert len(frame) == case['macroparticles'] == frame.id.nunique()
    block = bracket(b, c, a)
    phi = np.angle(np.exp(1j * (2 * np.pi * case['rf']['frequency_Hz'] * block.time_center
                               + case['rf']['phase_offsets_rad'][1])))
    fit = linregress(np.sin(phi), block.E_after - block.E_MeV)
    row = dict(emittance=e, job=job['job'], gap=1, particles=len(block),
               voltage_kV=float(fit.slope * 1000), stderr_kV=float(fit.stderr * 1000),
               offset_keV=float(fit.intercept * 1000), R_squared=float(fit.rvalue ** 2),
               mean_phase_rad=float(np.angle(np.mean(np.exp(1j * phi)))),
               sigma_phase_rad=float(np.std(phi)))
    rows.append(row)
    print(json.dumps(row), flush=True)
out = base / 'analysis/results/rf-60kv-smokes-20261127'
out.mkdir(parents=True, exist_ok=True)
(out / 'rf1-interim.json').write_text(json.dumps(dict(scope='RF1 only, no production gate',
                                                   results=rows), indent=2) + '\n')
