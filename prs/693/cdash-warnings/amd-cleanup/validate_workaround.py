"""Exercise the tracked CMake cleanup on private copies of the upstream header."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

repo = Path("/Users/adelmann/git/opalx-tps")
shared = Path("/Users/adelmann/git/ippl/build_openmp/_deps/kokkoskernels-src")
relative = Path("batched/dense/impl/KokkosBatched_Getrf_Serial_Internal.hpp")
module = repo / "cmake/KokkosKernelsWorkarounds.cmake"
root = Path("/tmp/opalx-amd-workaround-fixtures")
root.mkdir(exist_ok=True)
out = Path(__file__).parent
original = (shared / relative).read_bytes()
shared_sha = hashlib.sha256(original).hexdigest()
line = b"    auto A0    = Kokkos::subview(A_current, Kokkos::ALL, Kokkos::pair<int, int>(0, n1));\n"
assert original.count(line) == 1
expected = original.replace(line, b"")
results = []

def run(label, source):
    driver = root / (label + ".cmake")
    driver.write_text(f'include("{module}")\nopalx_patch_kokkos_getrf("{source}")\n')
    proc = subprocess.run(["cmake", "-P", str(driver)], capture_output=True, text=True)
    (out / (label + ".log")).write_text(proc.stdout + proc.stderr)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    results.append(dict(case=label, status=proc.returncode))

pristine = root / "pristine"
header = pristine / relative
header.parent.mkdir(parents=True, exist_ok=True)
header.write_bytes(original)
run("pristine-cleanup", pristine)
assert header.read_bytes() == expected
# The separate host-recursive A0 declaration must survive.
assert b"auto A0    = Kokkos::subview(A, " in header.read_bytes()
os.utime(header, (1234567890, 1234567890))
run("already-patched-idempotence", pristine)
assert header.read_bytes() == expected and header.stat().st_mtime_ns == 1234567890000000000
unknown = root / "unknown"
u = unknown / relative
u.parent.mkdir(parents=True, exist_ok=True)
u.write_bytes(original + b"\n// modified checkout must remain untouched\n")
before = u.read_bytes()
run("unknown-header-preserved", unknown)
assert u.read_bytes() == before
run("missing-source", root / "missing")
run("empty-source", "")

for populated in [False, True]:
    label = "ippl-provided-fetched-target" if populated else "installed-target"
    source = root / label
    h = source / relative
    h.parent.mkdir(parents=True, exist_ok=True)
    h.write_bytes(original)
    project = root / (label + "-project")
    project.mkdir(exist_ok=True)
    text = f"""cmake_minimum_required(VERSION 3.24)
project(WorkaroundFixture LANGUAGES NONE)
list(PREPEND CMAKE_MODULE_PATH "{repo / 'cmake'}")
include(FetchContent)
add_library(Kokkos::kokkos INTERFACE IMPORTED)
add_library(Kokkos::kokkoskernels INTERFACE IMPORTED)
"""
    if populated:
        text += f'FetchContent_Declare(KokkosKernels SOURCE_DIR "{source}")\nFetchContent_MakeAvailable(KokkosKernels)\n'
    text += f'include("{repo / "cmake/TPSDependencies.cmake"}")\n'
    (project / "CMakeLists.txt").write_text(text)
    proc = subprocess.run(["cmake", "-S", str(project), "-B", str(project / "build")], capture_output=True, text=True)
    (out / (label + ".log")).write_text(proc.stdout + proc.stderr)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert h.read_bytes() == (expected if populated else original)
    results.append(dict(case=label, status=proc.returncode))
assert hashlib.sha256((shared / relative).read_bytes()).hexdigest() == shared_sha
(out / "workaround-results.json").write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps(results, indent=2))
