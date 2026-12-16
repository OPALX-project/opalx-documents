#!/usr/bin/env python3
"""Record, never hide or relax, the observed one-ULP HIP exact-equality failure."""
from pathlib import Path
import json,re,struct
R=Path(__file__).resolve().parent
log=R/'tests/TestReferencePath-np1/run.log'
text=log.read_text()
failures=re.findall(r'TestReferencePath.cpp:(\d+): Failure',text)
assert failures==['272'],failures
values=[float(v) for v in re.findall(r'Which is:\s*([\d.eE+\-]+)',text)]
assert len(values)==2
bits=lambda x:struct.unpack('>Q',struct.pack('>d',x))[0]
distance=abs(bits(values[0])-bits(values[1]))
assert distance==1,distance
assert '[  PASSED  ] 3 tests.' in text
assert '[  FAILED  ] ReferencePathTest.LargePathsHaveOrderedPrefixesAndExactBoxes' in text
assert 'ASSERT_EQ(data(i, 3), d.dot(d));' in Path('/flash/project_465002453/opalx-pr705-20261204/unit_tests/SpaceCharge/TestReferencePath.cpp').read_text()
result=dict(status='KNOWN_UNIT_TEST_FAILURE',test='ReferencePathTest.LargePathsHaveOrderedPrefixesAndExactBoxes',
            source_line=272,values=values,ulp_distance=distance,relative_difference=abs(values[0]-values[1])/values[1],
            note='The ASSERT_EQ aborts this large-path test. Three other path tests pass. No source/tolerance edits; continue independent solver, path and native tracking checks, report this remaining failure.')
(R/'known-unit-test-failure.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
