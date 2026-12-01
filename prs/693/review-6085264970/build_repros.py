"""Reuse configured compile/link flags; no source tree or build configuration changes."""
from pathlib import Path
import json
import shlex
import subprocess

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-match')
PR = Path('/Users/adelmann/git/opalx-tps')
commands = json.loads((REPO / 'build_openmp/compile_commands.json').read_text())
for name, original, target, directory in [
    ('tps_repro', 'unit_tests/tps/numerical.cpp', 'tps_numerical', 'unit_tests/tps'),
    ('owner_repro', 'unit_tests/Algorithms/TestOrbitThreader.cpp', 'TestOrbitThreader', 'unit_tests/Algorithms'),
]:
    entry = next(e for e in commands if e['file'] == str(REPO / original))
    args = shlex.split(entry['command'])
    args[args.index(str(REPO / original))] = str(OUT / f'{name}.cpp')
    args[args.index('-o') + 1] = str(OUT / f'{name}.o')
    # Compile reviewed TPS/beamline headers; relevant implementations match the built library.
    if name == 'tps_repro':
        args.insert(1, '-I' + str(PR / 'src'))
    subprocess.run(args, cwd=entry['directory'], check=True)
    cwd = REPO / 'build_openmp' / directory
    args = shlex.split((cwd / f'CMakeFiles/{target}.dir/link.txt').read_text())
    args = [str(OUT / f'{name}.o') if a.endswith('.cpp.o') else a for a in args]
    args[args.index('-o') + 1] = str(OUT / name)
    subprocess.run(args, cwd=cwd, check=True)
    print('BUILT', name, flush=True)
