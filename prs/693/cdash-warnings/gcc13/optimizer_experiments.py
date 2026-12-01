"""Compile the actual modern-storage test and run actual-iterator stress checks.

Run inside the pinned GCC 13.5 container with /src and /deps mounts (read-only),
and this directory mounted writable at /results. Header changes stay in /results.
"""
import json
from pathlib import Path
import subprocess

root = Path('/results')
original = json.loads((root / 'modern-storage-command.json').read_text())
results = []


def compile_case(name, command):
    with (root / (name + '.log')).open('w') as log:
        status = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT).returncode
    text = (root / (name + '.log')).read_text()
    assert status == 0, (name, text)
    record = dict(case=name, compile_status=status,
                  overflow_warning='[-Waggressive-loop-optimizations]' in text)
    results.append(record)
    print(record, flush=True)


for level in ['-O0', '-O1', '-O2', '-O3']:
    compile_case('original' + level, [level if a == '-O3' else a for a in original])

for flag in ['-fno-inline', '-fno-tree-vrp', '-fno-strict-overflow']:
    compile_case('original' + flag, original + [flag])

# Equivalent equality expression; investigate whether evaluation order affects GCC.
variant = root / 'position-first/tps/Algebra/SliceIterator.h'
variant.parent.mkdir(parents=True, exist_ok=True)
text = Path('/src/src/tps/Algebra/SliceIterator.h').read_text()
before = 'cursor == rhs.cursor && stride == rhs.stride && position == rhs.position'
after = 'position == rhs.position && cursor == rhs.cursor && stride == rhs.stride'
assert text.count(before) == 2
variant.write_text(text.replace(before, after))
compile_case('position-first-O3', original[:1] + ['-I/results/position-first'] + original[1:])

copy = root / 'modern_storage_std_sort.cpp'
text = Path('/src/unit_tests/tps/modern_storage.cpp').read_text()
assert text.count('std::ranges::sort(') == 1
copy.write_text(text.replace('std::ranges::sort(', 'std::sort('))
compile_case('std-sort-O3', [str(copy) if a.endswith('/unit_tests/tps/modern_storage.cpp') else a
                             for a in original])

exceptions = ['/src/src/Utilities/' + name + '.cpp'
              for name in ['CLRangeError', 'ArithmeticError', 'OpalException']]
for variant_name, include in [('original', []), ('position-first', ['-I/results/position-first'])]:
    for mode, flags in [('O3', ['-O3']), ('ubsan', ['-O2', '-fsanitize=undefined',
                                                 '-fno-sanitize-recover=all'])]:
        name = 'stress-' + variant_name + '-' + mode
        binary = '/tmp/' + name
        command = ['g++', '-std=c++20', *flags, '-Wall', '-Wextra',
                   '-Waggressive-loop-optimizations', *include, '-I/src/src',
                   '/results/iterator_sort_stress.cpp', *exceptions, '-o', binary]
        compile_case(name, command)
        with (root / (name + '-run.log')).open('w') as log:
            status = subprocess.run(['timeout', '45', binary], stdout=log,
                                    stderr=subprocess.STDOUT).returncode
        results[-1]['run_status'] = status
        assert status == 0, name
        print((root / (name + '-run.log')).read_text(), flush=True)
(root / 'experiment-results.json').write_text(json.dumps(results, indent=2) + '\n')
