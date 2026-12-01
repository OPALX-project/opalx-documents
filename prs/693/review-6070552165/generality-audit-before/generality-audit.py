"""Build isolated audit cases against the existing checkout, without editing it."""
from pathlib import Path
import json
import os
import shlex
import subprocess
repo=Path('/Users/adelmann/git/opalx-tps')
output=Path(__file__).parent/'generality-audit'
output.mkdir(exist_ok=True)
source=(repo/'unit_tests/Algorithms/TestOrbitThreader.cpp').read_text().replace('"../TemporaryDirectory.h"','"'+str(repo/'unit_tests/TemporaryDirectory.h')+'"')
source+=r'''

TEST_F(OrbitThreaderTest, GeneralityAuditEmptyOrderRange) {
    using Series = tps::Tps<double>;
    Series constant(0, 7);
    constant[0] = 3.;
    // No overlap with the component's degree: the mathematical projection is zero.
    // Cold cache throws before the current std::copy can execute an invalid range.
    EXPECT_NO_THROW((void)constant.filter(4, 5));
    // A warm cache must not make the same request unsafe. Inspect bounds only;
    // executing this reversed copy would invoke undefined behavior.
    const auto* cache = tps::TpsData::getTpsData(5, 7);
    const int lower = cache->getSize(3), upper = cache->getSize(0);
    std::cout << "AUDIT filter(4,5), stored degree0: copy begin=" << lower
              << " end=" << upper << " allocation=" << constant.getSize() << '\n';
    EXPECT_LE(lower, upper) << "Current filter would pass a reversed range to std::copy";
}

TEST_F(OrbitThreaderTest, GeneralityAuditSharedOwnersWithoutLocalPass) {
    auto bunch = makeBunch(0);
    DummyBeamline line;
    DefaultVisitor visitor(line, false, false);
    OpalBeamline original;
    DriftRep drift("SHARED");
    drift.getGeometry().setElementLength(.1);
    drift.setCSTrafoGlobal2Local(CoordinateSystemTrafo(Vector_t<double, 3>(0.), Quaternion()));
    drift.fixPosition();
    original.visit(drift, visitor, *bunch);
    original.prepareSections();
    // This copy is supported today and shares the runtime ElementBase objects.
    OpalBeamline mapped = original;
    PartData particle(1, 9.382720813e8, 1e6);
    auto entrance = LinearTransferMapBuilder::initialFrame(mapped, {0, 0, 1});
    entrance.momentum = {0, 0, 1};
    auto exit = entrance;
    exit.position(2) = exit.pathLength = .1;
    exit.time = .1 * std::sqrt(2.) / Physics::c;
    LinearTransferMapBuilder builder(mapped, particle, 1e-11);
    const auto result = builder.build({{entrance}, {exit}}, 0);
    ASSERT_TRUE(result.pass);
    std::vector<std::pair<std::shared_ptr<ElementBase>, LinearTransferMapAttachment>> attachments;
    std::map<std::shared_ptr<ElementBase>, std::size_t, std::owner_less<std::shared_ptr<ElementBase>>> ordinal;
    for (const auto& segment : result.segments)
        for (const auto& owner : segment.owners)
            attachments.push_back({owner, {segment.map, ordinal[owner]++}});
    ASSERT_FALSE(attachments.empty());
    mapped.publishTransferMapPass(result.pass, attachments);
    ASSERT_FALSE(original.getTransferMapPass());
    const auto owner = *original.getElements().begin();
    ASSERT_TRUE(owner->hasLinearTransferMaps());
    std::cout << "AUDIT original has no pass, but shared owner has map attachments\n";
    original.visit(drift, visitor, *bunch);
    EXPECT_FALSE(owner->hasLinearTransferMaps())
        << "Append guard skips invalidation when another lattice published onto shared owners";
}
'''
sourcepath=output/'generality-probe.cpp'
sourcepath.write_text(source)
build=repo/'build_openmp/unit_tests/Algorithms'
flags={}
for line in (build/'CMakeFiles/TestOrbitThreader.dir/flags.make').read_text().splitlines():
 if line.startswith(('CXX_DEFINES =','CXX_INCLUDES =','CXX_FLAGS =')):
  key,value=line.split('=',1);flags[key.strip()]=shlex.split(value)
obj=output/'generality-probe.o'
binary=output/'generality-probe'
compile=['/opt/homebrew/opt/llvm@21/bin/clang++',*flags['CXX_DEFINES'],*flags['CXX_INCLUDES'],*flags['CXX_FLAGS'],'-c',str(sourcepath),'-o',str(obj)]
link=shlex.split((build/'CMakeFiles/TestOrbitThreader.dir/link.txt').read_text())
link=[str(obj) if word=='CMakeFiles/TestOrbitThreader.dir/TestOrbitThreader.cpp.o' else word for word in link]
link[link.index('-o')+1]=str(binary)
with (output/'build.log').open('w') as log:
 subprocess.run(compile,cwd=build,stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run(link,cwd=build,stdout=log,stderr=subprocess.STDOUT,check=True)
spec=json.loads((Path(__file__).parent/'ctest-inventory.json').read_text())
commands=[]
for name in ['TestOrbitThreader','TestTransferMapStorageMPI']:
 command=next(t['command'] for t in spec['tests'] if t['name']==name)
 index=next(i for i,word in enumerate(command) if Path(word).name==name)
 launch=command[:index]+[str(binary),'--gtest_filter=OrbitThreaderTest.GeneralityAudit*']
 with (output/(name+'.log')).open('w') as log:
  result=subprocess.run(launch,cwd=output,env={**os.environ,'OMP_NUM_THREADS':'2','OMP_PROC_BIND':'false'},stdout=log,stderr=subprocess.STDOUT,timeout=60)
 commands.append(dict(target=name,command=launch,returncode=result.returncode))
 print(name,'audit probe exit:',result.returncode)
(output/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
