#!/usr/bin/env python3
"""Replay archived issue551 checks in a temporary workspace."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

P = Path(__file__).resolve().parent
FOLDERS = ['issue551-r34-20261127', 'issue551-fringe-convention-20261127',
           'issue551-maxwell-field-20261127']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--full', action='store_true',
                        help='Recompute investigations before checking results')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='opalx-551-archive-') as temp:
        work = Path(temp)
        for folder in FOLDERS:
            shutil.copytree(P/'investigations'/folder, work/folder)
        with zipfile.ZipFile(P/'inputs/opalx-551-reproduction.zip') as z:
            z.extractall(work/FOLDERS[0])
        jobs = []
        if args.full:
            jobs += [(0, 'investigate_endpoints.py', []),
                     (0, 'investigate_endpoints.py',
                      ['--matched-only', '--eps', '5e-6', '--step-divisor', '40', '--tag', 'refined']),
                     (1, 'analyze_convention.py', []),
                     (1, 'analyze_convention.py', ['--divisor', '20', '--tag', 'refined']),
                     (2, 'validate.py', []), (2, 'extended_checks.py', [])]
        jobs += [(0, 'verify_results.py', []), (1, 'verify_analysis.py', []),
                 (2, 'reconcile_eremey_reply.py', [])]
        for index, script, flags in jobs:
            print(f'Running {script}', flush=True)
            subprocess.run([sys.executable, str(work/FOLDERS[index]/script), *flags], check=True)
    print('Archived checks passed; archive files were not modified.')


if __name__ == '__main__':
    main()
