import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
const source='/Users/adelmann/git/opalx-match';
const evidence=path.dirname(new URL(import.meta.url).pathname);
const _case='${_case}';
const pending={};
const replace=(text,before,after)=>{if(!text.includes(before))throw Error('Missing text '+before.slice(0,100));return text.replace(before,after);};
const stage=(file,before,after)=>{pending[file]={beforeHash:crypto.createHash('sha256').update(before).digest('hex'),after};};
{
 const file='unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp';
 const before=fs.readFileSync(path.join(source,file),'utf8');let text=before;
 text=replace(text,'#include <memory>','#include <map>\n#include <memory>');
 text=replace(text,'    class DbaKvTest : public ::testing::Test {',`    // The lattice, reference pass and half-maps are immutable for these tests.
    // Own them together and destroy them before Kokkos/MPI finalization. Tests
    // that change fields, geometry or axes deliberately build independent cells.
    class ReferencePlans {
    public:
        ReferencePlans() : source_m(cell_m.source()) {}
        const LinearTransferMapBuilder::Result& source() const { return source_m; }
        const SpaceChargeTransportPlan& plan(std::size_t ns) {
            if (const auto found = plans_m.find(ns); found != plans_m.end())
                return found->second;
            return plans_m.emplace(
                    ns, buildSpaceChargeTransportPlan(
                                cell_m.lattice, cell_m.species, *source_m.pass, rayDt,
                                cell_m.settings(ns), "DBA immutable test cell"))
                    .first->second;
        }
    private:
        DbaCell cell_m;
        const LinearTransferMapBuilder::Result source_m;
        std::map<std::size_t, SpaceChargeTransportPlan> plans_m;
    };
    class DbaKvTest : public ::testing::Test {`);
 text=replace(text,'        static void TearDownTestSuite() {\n            delete gmsg;', '        static void TearDownTestSuite() {\n            referencePlans_m.reset();\n            delete gmsg;');
 text=replace(text,'        int oldOrder;','        ReferencePlans& referencePlans() {\n            if (!referencePlans_m) referencePlans_m = std::make_unique<ReferencePlans>();\n            return *referencePlans_m;\n        }\n        inline static std::unique_ptr<ReferencePlans> referencePlans_m;\n        int oldOrder;');
 // Only the unmodified normal-frame fixtures may share this snapshot.
 const normalTests=[
  'ActualDbaHalfMapsAndMidpointKicksConvergeToKvTransport',
  'OuterIterationRecoversZeroCurrentAndConvergesToIndependentKvWithNs',
  'OuterIterationPreservesActionsAndAgreesForDifferentSeedsAndDamping',
  'OuterIterationRejectsInvalidInputsAndNeverPublishesUnconvergedCovariance',
  'OuterIterationChecksLowerCurrentAgainstIndependentKvInsteadOfFittingOneCurrent'];
 for(const name of normalTests){
  const begin=text.indexOf('TEST_F(DbaKvTest, '+name+')');
  if(begin<0)throw Error(name);
  const next=text.indexOf('\nTEST_F(',begin+1),end=next<0?text.length:next;
  let part=text.slice(begin,end);
  const setup=/DbaCell cell;\n\s*const auto source\s*= cell\.source\(\);/;
  if(!setup.test(part))throw Error('Missing cell setup '+name);
  part=part.replace(setup,name===normalTests[0]?'const auto& source = referencePlans().source();':'');
  // Two fixtures use a differently indented setup.
  const pattern=/const auto plan\s*= buildSpaceChargeTransportPlan\(\s*cell\.lattice, cell\.species, \*source\.pass, rayDt, cell\.settings\((ns|\d+)\),\s*"[^"]+"\);/g;
  const changed=part.replace(pattern,(_,ns)=>'const auto& plan = referencePlans().plan('+ns+');');
  if(changed===part)throw Error('No plan replacement '+name);
  text=text.slice(0,begin)+changed+text.slice(end);
 }
 stage(file,before,text);
}
{
 const file='unit_tests/Track/TestMatchCmd.cpp';
 const before=fs.readFileSync(path.join(source,file),'utf8');let text=before;
 const testStart=text.indexOf('TEST_F(MatchCommandTest, CoastingKvUsesRetainedCofSnapshotAndPublishesOnlyConvergedValues)');
 if(testStart<0)throw Error('Missing native command test');
 const body=text.slice(testStart);
 const initStart=body.indexOf('        // Native six-cell');
 const matchStart=body.indexOf('        ASSERT_NO_THROW(match->execute());');
 let init=body.slice(initStart,matchStart);
 for(const name of ['beam','cof','match'])init=replace(init,'auto* '+name+' =',name+' =');
 init=replace(init,'auto* ring =','ring =');
 init=replace(init,'ASSERT_NO_THROW(cof->execute());','cof->execute();');
 const helper=`    // OpalData owns the commands/elements. Each test gets an independent setup;
    // the fixture never shares mutable parser state across test cases.
    struct NativeKvCommands {
        Beam* beam;
        NativeRing* ring;
        CofCmd* cof;
        MatchCmd* match;
        NativeKvCommands() {
${init}        }
    };
`;
 text=replace(text,'}  // namespace\n\nTEST_F(MatchCommandTest, Registration',helper+'}  // namespace\n\nTEST_F(MatchCommandTest, Registration');
 const checkEnd=body.indexOf('        Attributes::setReal(*match->findAttribute("CURRENT"), -1);');
 const checks=body.slice(matchStart,checkEnd);
 const failureEnd=body.indexOf('    } catch (const OpalException& error)');
 let failures=body.slice(checkEnd,failureEnd);
  failures=replace(failures,'        EXPECT_THROW(cof->execute(), OpalException);',`        // Test COF result invalidation with a deterministic validation failure,
        // avoiding an unrelated expensive solve on deliberately broken geometry.
        Attributes::setReal(*cof->findAttribute("DT"), 0);
        EXPECT_THROW(cof->execute(), OpalException);`);
 const setup=`        const NativeKvCommands commands;
        auto* beam = commands.beam;
        auto* ring = commands.ring;
        auto* match = commands.match;
`;
 const exception=`    } catch (const OpalException& error) {
        FAIL() << error.where() << ": " << error.what();
    }
}
`;
 const tests=`TEST_F(MatchCommandTest, CoastingKvPreservesRetainedCofSnapshot) {
    try {
${setup}${checks}${exception}
TEST_F(MatchCommandTest, CoastingKvFailedRerunsInvalidateResults) {
    try {
        const NativeKvCommands commands;
        auto* match = commands.match;
        auto* cof = commands.cof;
        ASSERT_NO_THROW(match->execute());
        ASSERT_TRUE(MatchCmd::findResult("KV_MATCH").kv);
${failures}${exception}`;
 text=text.slice(0,text.indexOf('TEST_F(MatchCommandTest, CoastingKvUsesRetainedCofSnapshotAndPublishesOnlyConvergedValues)'))+tests;
 stage(file,before,text);
}
{
 const file='unit_tests/Track/CMakeLists.txt';const before=fs.readFileSync(path.join(source,file),'utf8');
 let text=replace(before,'add_opalx_test(TestMatchCmd USE_GTEST_MAIN LABELS tps)\nadd_opalx_test(TestMatchCmdMPI SOURCES TestMatchCmd.cpp NUM_PROCS 2 USE_GTEST_MAIN LABELS tps)',`# Native COF/MATCH checks each do substantial ray work in Debug. Keep their
# independent lifecycles in bounded targets, using the standard helper/launcher
# and its unchanged 300-second timeout. Every GTest case runs exactly once.
add_opalx_test(TestMatchCmd USE_GTEST_MAIN LABELS tps
               ARGS --gtest_filter=-MatchCommandTest.CoastingKv*)
add_opalx_test(TestMatchCmdMPI SOURCES TestMatchCmd.cpp NUM_PROCS 2 USE_GTEST_MAIN LABELS tps
               ARGS --gtest_filter=-MatchCommandTest.CoastingKv*)
foreach(_case PreservesRetainedCofSnapshot FailedRerunsInvalidateResults)
  add_opalx_test(TestMatchCmdKv_${_case} SOURCES TestMatchCmd.cpp USE_GTEST_MAIN LABELS tps
                 ARGS --gtest_filter=MatchCommandTest.CoastingKv${_case})
  add_opalx_test(TestMatchCmdKv_${_case}MPI SOURCES TestMatchCmd.cpp NUM_PROCS 2
                 USE_GTEST_MAIN LABELS tps
                 ARGS --gtest_filter=MatchCommandTest.CoastingKv${_case})
endforeach()`);
 stage(file,before,text);
}
fs.writeFileSync(path.join(evidence,'performance-pending.json'),JSON.stringify(pending,null,2)+'\n');
console.log('Prepared '+Object.keys(pending).join(', '));
