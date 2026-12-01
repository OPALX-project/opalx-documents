#!/Users/adelmann/.venv-h6/bin/python
"""Validate aggregation and save TPS coverage tables and uncovered source lines."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--destination', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    build, destination = args.build.resolve(), args.destination.resolve()
    metadata = json.loads((build / 'metadata.json').read_text())
    repo = Path(metadata['baseline']).parent
    root = repo / 'src/tps'
    llvm = Path('/opt/homebrew/opt/llvm@21/bin')
    sources = sorted(str(p) for p in root.rglob('*') if p.suffix in ['.cpp', '.h', '.hpp'])
    executables = sorted({str(build / 'bin' / Path(a).name)
                          for t in metadata['tests'] for a in t['command']
                          if a.startswith(str(Path(metadata['baseline']) / 'bin') + '/')})

    def command(mode, objects, *options):
        result = [str(llvm / 'llvm-cov'), mode, objects[0],
                  '-instr-profile=' + str(build / 'reports/coverage.profdata')]
        for obj in objects[1:]:
            result += ['-object', obj]
        return result + list(options) + sources

    def collect(mode, objects, *options):
        return subprocess.run(command(mode, objects, *options), text=True,
                              capture_output=True, check=True)

    forward = json.loads((build / 'reports/coverage.json').read_text())['data'][0]
    reverse_run = collect('export', list(reversed(executables)))
    reverse = json.loads(reverse_run.stdout)['data'][0]
    by_file = lambda data: {f['filename']: f['summary'] for f in data['files']}
    assert by_file(forward) == by_file(reverse), 'Binary-order-dependent file summaries'
    assert forward['totals'] == reverse['totals'], 'Binary-order-dependent totals'
    dump = collect('report', executables, '--dump')
    diagnostic = dump.stdout + '\n' + dump.stderr
    (build / 'logs/mapping-validation.log').write_text(diagnostic)
    mismatches = re.findall(r"hash-mismatch: No profile record found for '([^']+)' "
                            r"with hash = (0x[0-9a-fA-F]+)", diagnostic)
    assert not any(int(h, 16) for _, h in mismatches), 'Nonzero profile hash mismatch'
    tps_mismatches = {name for name, _ in mismatches
                      if name.startswith(('_ZN3tps', '_ZNK3tps'))}
    assert not tps_mismatches, f'TPS profile mismatches: {tps_mismatches}'

    lcov = collect('export', executables, '-format=lcov')
    (build / 'reports/coverage.lcov').write_text(lcov.stdout)
    rows, missing = [], []
    mapped = set()
    for file in forward['files']:
        path = Path(file['filename'])
        assert path.is_relative_to(root), path
        mapped.add(path)
        summary = file['summary']
        rows.append(dict(file=str(path.relative_to(root)),
                         lines_covered=summary['lines']['covered'],
                         lines_total=summary['lines']['count'],
                         line_percent=summary['lines']['percent'],
                         branches_covered=summary['branches']['covered'],
                         branches_total=summary['branches']['count'],
                         branch_percent=summary['branches']['percent']))
    current = None
    lines = []
    for record in lcov.stdout.splitlines():
        if record.startswith('SF:'):
            current = Path(record[3:])
            lines = current.read_text().splitlines()
        elif current is not None and current.is_relative_to(root) and record.startswith('DA:'):
            number, count = map(int, record[3:].split(',')[:2])
            if count == 0:
                missing.append(dict(file=str(current.relative_to(root)), line=number,
                                    source=lines[number - 1]))
    frame = pd.DataFrame(rows).sort_values('file')
    uncovered = pd.DataFrame(missing).drop_duplicates(['file', 'line']).sort_values(['file', 'line'])
    destination.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination / 'coverage-by-file.csv', index=False, float_format='%.4f')
    uncovered.to_csv(destination / 'uncovered-lines.csv', index=False)
    summary = dict(commit=metadata['commit'], totals=forward['totals'],
                   test_runs=len(metadata['tests']), profile_count=len(list((build / 'profiles').glob('*.profraw'))),
                   mapping_mismatches=len(mismatches), binary_order_independent=True,
                   unmapped_sources=sorted(str(Path(s).relative_to(root)) for s in sources
                                          if Path(s) not in mapped))
    (destination / 'coverage-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    shutil.copy2(build / 'reports/summary.txt', destination / 'llvm-coverage-summary.txt')
    shutil.copy2(build / 'logs/tests.log', destination / 'coverage-tests.log')
    shutil.copy2(build / 'metadata.json', destination / 'measurement-metadata.json')
    print(frame.to_string(index=False, float_format=lambda v: f'{v:.2f}'))
    print(json.dumps(summary, indent=2))
    print('Uncovered source lines saved:', len(uncovered))


if __name__ == '__main__':
    main()
