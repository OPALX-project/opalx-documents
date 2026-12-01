"""Exercise the ownership regression against pre-fix method bodies without a checkout edit.

Compile old OpalBeamline.cpp against the current header so all linked objects use
the same layout. The additional private snapshot member remains unused in the old
implementation. Link this object before the archive to select the old methods.
"""
from pathlib import Path
import json
import os
import shlex
import subprocess

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/adelmann/git/opalx-tps')
source = OUT / 'old-OpalBeamline.cpp'
source.write_bytes(subprocess.check_output(['git', 'show', 'HEAD:src/Elements/OpalBeamline.cpp'], cwd=REPO))
commands = json.loads((REPO / 'build_openmp/compile_commands.json').read_text())
entry = next(e for e in commands if e['file'] == str(REPO / 'src/Elements/OpalBeamline.cpp'))
args = shlex.split(entry['command'])
obj = str(OUT / 'old-OpalBeamline.o')
args[args.index('-o') + 1] = obj
args[args.index(str(REPO / 'src/Elements/OpalBeamline.cpp'))] = str(source)
subprocess.run(args, cwd=entry['directory'], check=True)
cwd = REPO / 'build_openmp/unit_tests/Algorithms'
args = shlex.split((cwd / 'CMakeFiles/TestOrbitThreader.dir/link.txt').read_text())
args.insert(next(i for i, a in enumerate(args) if a.endswith('.cpp.o')), obj)
exe = str(OUT / 'old-owner-regression')
args[args.index('-o') + 1] = exe
subprocess.run(args, cwd=cwd, check=True)
inventory = json.loads((OUT / 'ctest-inventory.json').read_text())
launch = next(t['command'][:-1] for t in inventory['tests'] if t['name'] == 'TestOrbitThreader')
with (OUT / 'old-owner-regression.log').open('w') as log:
    result = subprocess.run(launch + [exe, '--gtest_filter=OrbitThreaderTest.SharedBeamlinePassesKeepIndependentOwnerSnapshots'],
                            cwd=cwd, env={**os.environ, 'OMP_NUM_THREADS': '2', 'OMP_PROC_BIND': 'false'},
                            stdout=log, stderr=subprocess.STDOUT, timeout=60)
assert result.returncode != 0, 'ownership regression unexpectedly passed old implementation'
text = (OUT / 'old-owner-regression.log').read_text()
assert '[  FAILED  ] OrbitThreaderTest.SharedBeamlinePassesKeepIndependentOwnerSnapshots' in text
(OUT / 'old-ownership-result.json').write_text(json.dumps(dict(old_implementation_exit=result.returncode,
                                                            expected_regression_failed=True), indent=2) + '\n')
print('Old ownership implementation rejected:', result.returncode)
