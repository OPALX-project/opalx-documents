"""Collect final CTest results and verify the reviewed source snapshot."""
from pathlib import Path
import json,re,hashlib,xml.etree.ElementTree as ET,subprocess
HERE=Path(__file__).resolve().parent
ROOT=Path('/Users/adelmann/git/opalx-match')
inventory=json.loads((HERE/'test-inventory.json').read_text())['tests']
ranks=lambda t:int(t['command'][t['command'].index('-n')+1])
assert len(inventory)==211
assert sum(ranks(t)==2 for t in inventory)==26
results={}
for mode in ('release','debug'):
 tree=ET.parse(HERE/f'{mode}-all.xml').getroot()
 assert tree.attrib['tests']=='211' and tree.attrib['failures']=='0' and tree.attrib['skipped']=='0'
 tests=tree.findall('testcase');assert len(tests)==211
 elapsed=float(re.search(r'Total Test time \(real\) =\s*([0-9.]+)',(HERE/f'{mode}-all.log').read_text())[1])
 timing={t.attrib['name']:float(t.attrib['time']) for t in tests}
 full=(HERE/f'{mode}-LastTest.log').read_text(errors='replace')
 skips=sorted({re.sub(r' \(\d+ ms\)$','',m.strip()) for m in re.findall(r'\[  SKIPPED \] ([^\n]+)',full) if '.' in m and not m[0].isdigit()})
 assert len(skips)==7
 assert 'MatchCommandTest.IdenticalNestedRingDeclarationsIgnorePreparationMembership' in full
 assert 'MatchCommandTest.TrackRejectsSameNameLatticeEditsBeforeAllocating' in full
 assert timing['TestMatchCmd']<30 and timing['TestMatchCmdMPI']<30
 build=(HERE/f'{mode}-build.log').read_text(errors='replace')
 assert not re.search(r'\b(?:warning|error):',build)
 results[mode]={'passed':211,'failed':0,'skipped_ctest_targets':0,'two_rank_targets':26,'elapsed_s':elapsed,'conditional_gtest_skips':skips,'TestMatchCmd_s':timing['TestMatchCmd'],'TestMatchCmdMPI_s':timing['TestMatchCmdMPI'],'targets_over_30s':{name:time for name,time in timing.items() if time>30}}
for filename,value in json.loads((HERE/'tested-source-sha256.json').read_text()).items():
 assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==value
assert not re.search(r'\b(?:warning|error):',(HERE/'doxygen.log').read_text(errors='replace'),re.I)
subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
subprocess.run(['/opt/homebrew/opt/llvm@21/bin/clang-format','--dry-run','--Werror','src/Algorithms/ClosedOrbitInitialState.cpp','src/Algorithms/ClosedOrbitInitialState.h','unit_tests/Track/TestMatchCmd.cpp'],cwd=ROOT,check=True)
results['source_hashes_verified']=True
results['formatting_and_doxygen_clean']=True
results['branch']=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
results['base']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
results['uncommitted_files']=subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).splitlines()
assert len(results['uncommitted_files'])==3
(HERE/'results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
