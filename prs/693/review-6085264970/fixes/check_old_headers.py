"""Confirm new TPS regressions reject the unchanged pre-fix header implementations."""
from pathlib import Path
import json
import os
import shlex
import subprocess

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-tps')
baseline = OUT / 'old-headers'
for name in ['src/tps/Algebra/Tps.h', 'src/tps/Algebra/Tps.hpp']:
    path = baseline / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(subprocess.check_output(['git', 'show', 'HEAD:' + name], cwd=REPO))
commands = json.loads((REPO / 'build_openmp/compile_commands.json').read_text())
inventory = json.loads(subprocess.check_output(
    ['ctest', '--test-dir', str(REPO / 'build_openmp'), '--show-only=json-v1'], text=True))
(OUT / 'ctest-inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')
rows = []
for name in ['filter_precision', 'scalar_aliasing', 'stream_roundtrip']:
    target = 'tps_' + name
    entry = next(e for e in commands if e['file'] == str(REPO / f'unit_tests/tps/{name}.cpp'))
    args = shlex.split(entry['command'])
    obj = str(OUT / f'old-{name}.o')
    args[args.index('-o') + 1] = obj
    args.insert(1, '-I' + str(baseline / 'src'))
    subprocess.run(args, cwd=entry['directory'], check=True)
    cwd = REPO / 'build_openmp/unit_tests/tps'
    args = shlex.split((cwd / f'CMakeFiles/{target}.dir/link.txt').read_text())
    args = [obj if a.endswith('.cpp.o') else a for a in args]
    exe = str(OUT / f'old-{name}')
    args[args.index('-o') + 1] = exe
    subprocess.run(args, cwd=cwd, check=True)
    launch = next(t['command'][:-1] for t in inventory['tests'] if t['name'] == 'tps.' + name)
    with (OUT / f'old-{name}.log').open('w') as log:
        result = subprocess.run(launch + [exe], cwd=cwd,
                                env={**os.environ, 'OMP_NUM_THREADS': '2', 'OMP_PROC_BIND': 'false'},
                                stdout=log, stderr=subprocess.STDOUT, timeout=60)
    rows.append(dict(test=name, old_header_exit=result.returncode))
    assert result.returncode != 0, name + ' unexpectedly passed old headers'
    print(rows[-1], flush=True)
(OUT / 'old-header-results.json').write_text(json.dumps(rows, indent=2) + '\n')
