#!/Users/adelmann/.venv-h6/bin/python
"""Measure TPS coverage using a configured OPALX build and its actual CTest launchers.

Only the isolated output directory is modified. Recompile all TPS-dependent OPALX
objects, TPS itself and selected tests with LLVM source coverage; reuse other
objects/dependencies from the baseline. No dependency downloads or launcher changes.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys


def run(argv, *, cwd=None, log=None, env=None):
    if log:
        with Path(log).open('w') as stream:
            result = subprocess.run(argv, cwd=cwd, env=env, stdout=stream,
                                    stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f'Command failed ({result.returncode}); see {log}')
    else:
        return subprocess.check_output(argv, cwd=cwd, env=env, text=True)


def quote_cmake(value):
    value = str(value)
    assert ']==]' not in value
    return '[==[' + value + ']==]'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path('/Users/adelmann/git/opalx-tps'))
    parser.add_argument('--baseline', default='build_openmp')
    parser.add_argument('--output', default='build_tps_coverage_emitted')
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    repo = args.repo.resolve()
    baseline = (repo / args.baseline).resolve()
    output = (repo / args.output).resolve()
    if output.exists():
        raise RuntimeError(f'{output} already exists; use a fresh output directory')
    for sub in ['bin', 'lib', 'objects', 'logs', 'profiles', 'reports']:
        (output / sub).mkdir(parents=True, exist_ok=True)
    llvm = Path('/opt/homebrew/opt/llvm@21/bin')
    env = dict(os.environ, OMP_NUM_THREADS='2', OMP_PROC_BIND='false',
               LLVM_PROFILE_FILE=str(output / 'profiles' / '%m-%p.profraw'))
    database = json.loads((baseline / 'compile_commands.json').read_text())
    inventory = json.loads(run(['ctest', '--test-dir', str(baseline), '--show-only=json-v1']))
    tests = [t for t in inventory['tests'] if t['name'] == 'TestOrbitThreader'
             or any(p['name'] == 'LABELS' and 'tps' in p['value'] for p in t['properties'])]
    executables = sorted({Path(a) for t in tests for a in t['command']
                          if a.startswith(str(baseline / 'bin') + '/')})
    by_object = {}
    libraries = []
    for entry in database:
        command = shlex.split(entry['command'])
        obj = (Path(entry['directory']) / command[command.index('-o') + 1]).resolve()
        by_object[obj] = entry
        depfile = Path(str(obj) + '.d')
        if '/src/tps/' in entry['file'] or (
                '/CMakeFiles/opalx.dir/' in str(obj) and depfile.exists()
                and str(repo / 'src/tps') + '/' in depfile.read_text()):
            libraries.append(obj)

    links = []
    selected = set(libraries)
    for exe in executables:
        matches = list(baseline.glob(f'unit_tests/**/CMakeFiles/{exe.name}.dir/link.txt'))
        assert len(matches) == 1, (exe, matches)
        linkfile = matches[0]
        directory = linkfile.parent.parent.parent
        command = shlex.split(linkfile.read_text())
        objects = [(directory / a).resolve() for a in command if a.endswith('.o')]
        assert objects
        selected.update(objects)
        links.append((exe, directory, command))
    selected = sorted(selected)
    new_objects = {old: output / 'objects' / old.relative_to(baseline) for old in selected}
    metadata = dict(commit=run(['git', 'rev-parse', 'HEAD'], cwd=repo).strip(),
                    baseline=str(baseline), output=str(output),
                    compiler_version=run([str(llvm / 'clang++'), '--version']),
                    tests=tests, library_sources=[by_object[o]['file'] for o in libraries],
                    flags=['-O0', '-g', '-fprofile-instr-generate', '-fcoverage-mapping',
                           '-femit-all-decls'],
                    profile_file=env['LLVM_PROFILE_FILE'])
    (output / 'metadata.json').write_text(json.dumps(metadata, indent=2))
    print(f'Instrumenting {len(libraries)} library objects and '
          f'{len(selected) - len(libraries)} test objects for {len(tests)} CTest runs.', flush=True)

    def compile_one(old):
        entry = by_object[old]
        original = shlex.split(entry['command'])
        command = []
        skip = False
        for arg in original:
            if skip:
                skip = False
                continue
            if arg in ['-o', '-MF', '-MT', '-MQ']:
                skip = True
                continue
            if arg in ['-MD', '-MMD'] or arg.startswith(('-O', '-ffile-prefix-map=')):
                continue
            command.append(arg)
        new = new_objects[old]
        new.parent.mkdir(parents=True, exist_ok=True)
        # Emit inline definitions to avoid zero-hash dummy mappings winning over
        # real mappings when llvm-cov aggregates many executables. This is solely
        # a coverage-build flag; production compilation is unchanged.
        command += ['-O0', '-g', '-fprofile-instr-generate', '-fcoverage-mapping',
                    '-femit-all-decls',
                    '-fcoverage-compilation-dir=' + str(repo), '-o', str(new)]
        name = str(old.relative_to(baseline)).replace('/', '__')
        (output / 'logs' / (name + '.command.json')).write_text(json.dumps(command))
        run(command, cwd=entry['directory'], log=output / 'logs' / (name + '.log'))
        print('Compiled ' + str(Path(entry['file']).relative_to(repo)), flush=True)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(compile_one, selected))
    for library, marker in [('libtps.a', '/CMakeFiles/tps.dir/'),
                            ('libopalx.a', '/CMakeFiles/opalx.dir/')]:
        archive = output / 'lib' / library
        shutil.copy2(baseline / 'lib' / library, archive)
        replacement = [str(new_objects[o]) for o in libraries if marker in str(o)]
        assert replacement
        run([str(llvm / 'llvm-ar'), 'rcs', str(archive), *replacement])

    def link_one(item):
        exe, directory, original = item
        command = []
        skip = False
        for arg in original:
            if skip:
                skip = False
                continue
            if arg == '-o':
                skip = True
                continue
            if arg.startswith('-O'):
                continue
            if arg.endswith(('.o', '.a', '.dylib')) and not arg.startswith('-'):
                path = (directory / arg).resolve()
                if path in new_objects:
                    arg = str(new_objects[path])
                elif path in [baseline / 'lib/libtps.a', baseline / 'lib/libopalx.a']:
                    arg = str(output / 'lib' / path.name)
                else:
                    arg = str(path)
            command.append(arg)
        command += ['-fprofile-instr-generate', '-o', str(output / 'bin' / exe.name)]
        (output / 'logs' / (exe.name + '.link.json')).write_text(json.dumps(command))
        run(command, cwd=directory, log=output / 'logs' / (exe.name + '.link.log'))

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(link_one, links))
    print('All instrumented executables linked.', flush=True)
    ctest = []
    for test in tests:
        command = [str(output / 'bin' / Path(a).name)
                   if a.startswith(str(baseline / 'bin') + '/') else a
                   for a in test['command']]
        ctest.append('add_test(' + ' '.join(map(quote_cmake, [test['name'], *command])) + ')')
        for prop in test['properties']:
            value = prop['value']
            if isinstance(value, list):
                value = ';'.join(map(str, value))
            ctest.append('set_tests_properties(' + quote_cmake(test['name']) + ' PROPERTIES '
                         + prop['name'] + ' ' + quote_cmake(value) + ')')
    (output / 'CTestTestfile.cmake').write_text('\n'.join(ctest) + '\n')
    run(['ctest', '--test-dir', str(output), '--output-on-failure', '-j2'],
        env=env, log=output / 'logs/tests.log')
    print('Coverage test runs passed.', flush=True)
    profiles = sorted((output / 'profiles').glob('*.profraw'))
    assert profiles
    merged = output / 'reports/coverage.profdata'
    run([str(llvm / 'llvm-profdata'), 'merge', '-sparse', *map(str, profiles), '-o', str(merged)],
        log=output / 'logs/profile-merge.log')
    objects = [str(output / 'bin' / exe.name) for exe in executables]
    common = [objects[0], '-instr-profile=' + str(merged)]
    for obj in objects[1:]:
        common += ['-object', obj]
    # Select exact paths to exclude tests, OPALX callers and dependencies.
    sources = sorted(str(p) for p in (repo / 'src/tps').rglob('*')
                     if p.suffix in ['.cpp', '.h', '.hpp'])
    common += sources
    report = run([str(llvm / 'llvm-cov'), 'report', *common, '-show-branch-summary'])
    (output / 'reports/summary.txt').write_text(report)
    print(report, flush=True)
    exported = run([str(llvm / 'llvm-cov'), 'export', *common])
    (output / 'reports/coverage.json').write_text(exported)
    run([str(llvm / 'llvm-cov'), 'show', *common, '-format=html',
         '-output-dir=' + str(output / 'reports/html'), '-show-branches=count',
         '-show-line-counts-or-regions'], log=output / 'logs/html.log')
    # Check binary-order independence and profile diagnostics before accepting totals.
    run([sys.executable, str(Path(__file__).with_name('summarize_tps_coverage.py')),
         '--build', str(output)], log=output / 'logs/validation-summary.log')
    print('Reports saved to ' + str(output / 'reports'), flush=True)


if __name__ == '__main__':
    main()
