"""Reproduce the source snapshot and validation summary for the 6D mode work."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--repo', type=Path, default=Path('/Users/adelmann/git/opalx-match'))
parser.add_argument('--snapshot', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parent
files = ['src/Algorithms/CanonicalModes6D.h', 'src/Algorithms/CanonicalModes6D.cpp',
         'unit_tests/Algorithms/TestCanonicalModes6D.cpp', 'src/Algorithms/CMakeLists.txt',
         'unit_tests/Algorithms/CMakeLists.txt', 'cmake/Doxyfile.tps.in']
hashes = {f: hashlib.sha256((args.repo/f).read_bytes()).hexdigest() for f in files}
snapshot = root/'tested-source-sha256.json'
if args.snapshot:
    snapshot.write_text(json.dumps(hashes, indent=2)+'\n')
    print('Recorded source snapshot:', len(hashes), 'files')
    raise SystemExit(0)
assert hashes == json.loads(snapshot.read_text()), 'Source changed during validation'
log = (root/'unit-tests.log').read_text()
match = re.search(r'(\d+)% tests passed, (\d+) tests failed out of (\d+)', log)
assert match and match[1] == '100' and match[2] == '0', 'Full CTest suite did not pass'
inventory = json.loads((root/'ctest-inventory.json').read_text())['tests']
assert len(inventory) == int(match[3])
mpi = []
for test in inventory:
    command = test['command']
    if '-n' in command and int(command[command.index('-n')+1]) > 1:
        mpi.append(test['name'])
focus = (root/'focused-tests.log').read_text()
assert '100% tests passed, 0 tests failed out of 2' in focus
assert focus.count('[  PASSED  ] 17 tests.') == 3, 'Expected 17 cases on one plus two ranks'
full = (args.repo/'build_openmp/Testing/Temporary/LastTest.log').read_text()
assert '[  SKIPPED ]' not in full and '***Skipped' not in log
build = (root/'build.log').read_text()
assert not re.search(r'\b(?:warning|error):', build)
warnings = (args.repo/'build_openmp/tps-doxygen-warnings.log').read_text()
assert not warnings.strip()
format_result = subprocess.run(['/opt/homebrew/opt/llvm@21/bin/clang-format','--dry-run','--Werror',
                                *[str(args.repo/f) for f in files if f.endswith(('.h','.cpp'))]],
                               text=True, capture_output=True)
assert format_result.returncode == 0, format_result.stderr
check = subprocess.run(['git','diff','--check'], cwd=args.repo, text=True, capture_output=True)
assert check.returncode == 0, check.stdout+check.stderr
head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=args.repo,text=True).strip()
result = dict(base_commit=head, ctest_total=len(inventory), ctest_passed=int(match[3]),
              ctest_failed=0, multi_rank_targets=len(mpi), multi_rank_tests=mpi,
              new_gtest_cases=17, new_test_ranks=[1,2], parameter_sweep_cases=24,
              elapsed_seconds=float(re.search(r'Total Test time \(real\) =\s*([\d.]+) sec',log)[1]),
              compiler_warnings=0, doxygen_warnings=0, format='PASS', diff_check='PASS',
              skipped_tests=0, source_hashes_unchanged=True, committed=False, pushed=False)
(root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
(root/'last-test.log').write_text(full)
(root/'doxygen-warnings.log').write_text(warnings)
print(json.dumps(result,indent=2))
