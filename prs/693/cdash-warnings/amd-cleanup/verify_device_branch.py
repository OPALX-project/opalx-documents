"""Compile real HostPolicy with its guarded device branch selected on Clang.

This reproduces preprocessor erasure without pretending to execute or compile HIP.
The callbacks' real host behavior is exercised by OPALX's RF unit tests.
"""
import json
from pathlib import Path
import shlex
import subprocess

repo = Path("/Users/adelmann/git/opalx-tps")
out = Path(__file__).parent
source = repo / "src/Algorithms/TrackReferenceStep.h"
baseline = out / "baseline-TrackReferenceStep.h"
baseline.write_bytes(subprocess.check_output(["git", "show", "HEAD:src/Algorithms/TrackReferenceStep.h"], cwd=repo))
commands = json.loads((repo / "build_openmp/compile_commands.json").read_text())
entry = next(e for e in commands if e["file"].endswith("/TestRFEventStep.cpp"))
args = shlex.split(entry["command"])
flags = []
i = 0
while i < len(args):
    if args[i] == "-o":
        i += 2
        continue
    if args[i] == "-c" or args[i] == entry["file"]:
        i += 1
        continue
    flags.append(args[i])
    i += 1
prefix = """#include <mpi.h>
#include <Kokkos_Atomic.hpp>
#include <Kokkos_NumericTraits.hpp>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <functional>
#include <stdexcept>
#include "OPALTypes.h"
#include "Steppers/BorisPusher.h"
#undef KOKKOS_IF_ON_HOST
#define KOKKOS_IF_ON_HOST(CODE) {}
#undef KOKKOS_IF_ON_DEVICE
#define KOKKOS_IF_ON_DEVICE(CODE) { KOKKOS_IMPL_STRIP_PARENS(CODE) }
"""
results = []
for label, header in [("baseline", baseline), ("patched", source)]:
    cpp = out / (label + "-device-branch.cpp")
    cpp.write_text(prefix + f'#include "{header}"\n')
    command = flags + ["-fsyntax-only", "-Werror=unused-parameter", "-ferror-limit=0", str(cpp)]
    proc = subprocess.run(command, cwd=entry["directory"], capture_output=True, text=True)
    diagnostics = proc.stdout + proc.stderr
    (out / (label + "-device-branch.log")).write_text(diagnostics)
    results.append(dict(version=label, status=proc.returncode,
                        unused_parameter_errors=diagnostics.count("error: unused parameter"), command=command))
assert results[0]["unused_parameter_errors"] == 20, results[0]
assert results[1]["status"] == 0, results[1]
(out / "device-branch-results.json").write_text(json.dumps(results, indent=2)+"\n")
print([{k:v for k,v in r.items() if k != "command"} for r in results])
