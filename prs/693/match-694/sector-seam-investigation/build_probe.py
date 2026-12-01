"""Build the external study with compiler/link settings from the configured OPALX CMake build."""
from pathlib import Path
import json,shlex,subprocess
root=Path(__file__).resolve().parent
repo=Path('/Users/adelmann/git/opalx-match')
work=repo/'build_openmp/unit_tests/Algorithms'
base=work/'CMakeFiles/TestSpaceChargeTransport.dir'
flags={}
for line in (base/'flags.make').read_text().splitlines():
    if ' = ' in line:
        k,v=line.split(' = ',1);flags[k]=shlex.split(v)
link=shlex.split((base/'link.txt').read_text())
compiler=link[0]
obj=root/'seam_probe.o'
command=[compiler,*flags['CXX_DEFINES'],*flags['CXX_INCLUDES'],*flags['CXX_FLAGS'],'-c',str(root/'seam_probe.cpp'),'-o',str(obj)]
subprocess.run(command,cwd=work,check=True)
link=[str(obj) if x.endswith('TestSpaceChargeTransport.cpp.o') else x for x in link]
link[link.index('-o')+1]=str(root/'seam_probe')
subprocess.run(link,cwd=work,check=True)
(root/'probe-build-commands.json').write_text(json.dumps([command,link],indent=2)+'\n')
