#!/usr/bin/env python3
"""Stage frozen RF90 inputs, changing only MAXSTEPS."""
from pathlib import Path
import hashlib
import json
import shutil

out = Path(__file__).resolve().parent
original = out.parent / 'input-snapshot'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['lattice.in', 'emittance-90-particles.dat']:
    shutil.copy2(str(original / name), str(out / name))
text = (original / 'benchmark.in').read_text()
assert text.count('MAXSTEPS=182825') == 1
cases = [('smoke-np2', 100, 2, 0), ('elapsed-np1', 11000, 1, 0),
         ('elapsed-np2', 11000, 2, 0), ('diagnostic-np2', 11000, 2, 100),
         ('diagnostic-np1', 11000, 1, 100)]
provenance = dict(frozen_source=str(original), cases=[], sources={})
for name in ['lattice.in', 'emittance-90-particles.dat', 'benchmark.in',
             'reference-path.dat', 'emittance-90-source-labels.npz']:
    provenance['sources'][name] = digest(original / name)
for name, steps, ranks, every in cases:
    run = out / name
    run.mkdir(exist_ok=True)
    assert not (run / 'STARTED').exists(), 'Refuse to overwrite an existing run: ' + name
    (run / 'benchmark.in').write_text(text.replace('MAXSTEPS=182825', 'MAXSTEPS=' + str(steps)))
    shutil.copy2(str(original / 'reference-path.dat'), str(run / 'reference-path.dat'))
    case = json.loads((original / 'case.json').read_text())
    case.update(max_steps=steps, nominal_turns=steps * case['dt_s'] / case['reference_period_s'])
    (run / 'case.json').write_text(json.dumps(case, indent=2) + '\n')
    provenance['cases'].append(dict(name=name, steps=steps, ranks=ranks, sample_every=every,
                                   input_sha256=digest(run / 'benchmark.in')))
(out / 'input-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
