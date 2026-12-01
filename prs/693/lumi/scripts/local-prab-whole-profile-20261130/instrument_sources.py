from pathlib import Path
r=Path('/Users/adelmann/git/opalx')
def edit(name, changes):
 p=r/name;s=p.read_text()
 for old,new in changes:
  assert s.count(old)==1,(name,old[:100],s.count(old))
  s=s.replace(old,new)
 p.write_text(s)
edit('src/Algorithms/ParallelTracker.cpp',[
 ('#include "Utilities/ExternalFieldTiming.h"','#include "Utilities/ExternalFieldTiming.h"\n#include "Utilities/TrackingTiming.h"'),
 ('void ParallelTracker::execute() {\n','void ParallelTracker::execute() {\n    using tracking_timing::Region;\n    using tracking_timing::Stage;\n    tracking_timing::initialize();\n    Region setupProfile(Stage::Setup);\n'),
 ('    terminalStepDt_m = 0;\n    cyclotronBunchLattice_m.reset();','    if (tracking_timing::enabled())\n        m << level1 << "Tracking profiling enabled: completed-device scopes (OPALX_PROFILE_TRACKING=1)." << endl;\n    terminalStepDt_m = 0;\n    cyclotronBunchLattice_m.reset();'),
 ('    bool firstSegment = true;','    setupProfile.stop();\n    Region loopProfile(Stage::Loop);\n    bool firstSegment = true;'),
 ('        while (stepsCompletedInSegment < stepsInSegment) {','        while (stepsCompletedInSegment < stepsInSegment) {\n            Region stepProfile(Stage::Step);\n            Region phaseProfile(Stage::Control);'),
 ('            if (boundaryControlled_m) {\n                prepareBoundaryStep','            if (boundaryControlled_m) {\n                phaseProfile.switchTo(Stage::SpaceCharge);\n                prepareBoundaryStep'),
 ('                if (spaceChargeFieldUpdate_m == SpaceChargeFieldUpdate::PRESTEP) {','                if (spaceChargeFieldUpdate_m == SpaceChargeFieldUpdate::PRESTEP) {\n                    phaseProfile.switchTo(Stage::SpaceCharge);'),
 ('                // First half of the time integration\n                timeIntegration1','                // First half of the time integration\n                phaseProfile.switchTo(Stage::Transport1);\n                timeIntegration1'),
 ('                if (spaceChargeFieldUpdate_m == SpaceChargeFieldUpdate::MIDPOINT) {','                if (spaceChargeFieldUpdate_m == SpaceChargeFieldUpdate::MIDPOINT) {\n                    phaseProfile.switchTo(Stage::SpaceCharge);'),
 ('                // Emit particles in the reference frame with their own fractional timesteps.','                phaseProfile.switchTo(Stage::Control);\n                // Emit particles in the reference frame with their own fractional timesteps.'),
 ('                // External field computation\n                computeExternalFields','                // External field computation\n                phaseProfile.switchTo(Stage::External);\n                computeExternalFields'),
 ('            // First half of the Thomas-BMT spin rotation','            phaseProfile.switchTo(Stage::Spin);\n            // First half of the Thomas-BMT spin rotation'),
 ('            // Second half of the time integration\n            try','            // Second half of the time integration\n            phaseProfile.switchTo(Stage::Transport2);\n            try'),
 ('            // Apply global processes (e.g. decay)','            phaseProfile.switchTo(Stage::Processes);\n            // Apply global processes (e.g. decay)'),
 ('            // Small sanity check','            phaseProfile.switchTo(Stage::Control);\n            // Small sanity check'),
 ('            // Update reference particle\n','            phaseProfile.switchTo(Stage::Reference);\n            // Update reference particle\n'),
 ('            // Enforce the transverse aperture','            phaseProfile.switchTo(Stage::Apertures);\n            // Enforce the transverse aperture'),
 ('            bool const psDump = Options::psDumpFreq > 0','            phaseProfile.switchTo(Stage::Losses);\n            bool const psDump = Options::psDumpFreq > 0'),
 ('            // Observe after acceptance and loss processing.','            phaseProfile.switchTo(Stage::Probes);\n            // Observe after acceptance and loss processing.'),
 ('            // Bound buffered probe data','            phaseProfile.switchTo(Stage::ProbeSave);\n            // Bound buffered probe data'),
 ('            // Dump phase space and statistics at configured intervals','            phaseProfile.switchTo(Stage::Output);\n            // Dump phase space and statistics at configured intervals'),
 ('            if (Options::printRankDistrFreq > 0','            phaseProfile.switchTo(Stage::EndStep);\n            if (Options::printRankDistrFreq > 0'),
 ('    if (kineticEnergyStop_m > 0 && !energyTargetReached_m)','    loopProfile.stop();\n    Region finalProfile(Stage::Final);\n    if (tracking_timing::enabled() && ippl::Comm->rank() == 0)\n        tracking_timing::printBatchCounts(std::cout);\n    if (kineticEnergyStop_m > 0 && !energyTargetReached_m)'),
 ('    const auto frames   = makeSpaceChargeFrameTransforms();','    tracking_timing::Region prepareProfile(tracking_timing::Stage::SCPrepare);\n    const auto frames   = makeSpaceChargeFrameTransforms();'),
 ('    spaceChargeSolver_m->solve(context);','    prepareProfile.stop();\n    spaceChargeSolver_m->solve(context);'),
 ('        // Bunch bounds for this container;','        tracking_timing::Region apertureQuery(\n            tracking_timing::Stage::ApertureQuery, tracking_timing::inApertures);\n        // Bunch bounds for this container;'),
 ('        for (const auto& element : ordered) {','        apertureQuery.stop();\n        for (const auto& element : ordered) {'),
 ('                pc->transformBunch(refToLocalCSTrafo);','                const tracking_timing::Region apertureFrame(\n                    tracking_timing::Stage::ApertureFrames, tracking_timing::inApertures);\n                pc->transformBunch(refToLocalCSTrafo);'),
 ('                func(element, pc);','                const tracking_timing::Region apertureMark(\n                    tracking_timing::Stage::ApertureMark, tracking_timing::inApertures);\n                func(element, pc);'),
 ('                pc->transformBunch(localToRefCSTrafo);','                const tracking_timing::Region apertureFrame(\n                    tracking_timing::Stage::ApertureFrames, tracking_timing::inApertures);\n                pc->transformBunch(localToRefCSTrafo);'),
 ('    size_t localMarked = 0;\n    forEachElementInBunchFrame(','    const tracking_timing::ApertureContext apertureContext;\n    size_t localMarked = 0;\n    forEachElementInBunchFrame('),
 ('    updateReferenceParticles(pusher);\n    updateRefToLabCSTrafo();','    tracking_timing::timed(tracking_timing::Stage::RefAdvance, [&] { updateReferenceParticles(pusher); });\n    tracking_timing::timed(tracking_timing::Stage::RefFrame, [&] { updateRefToLabCSTrafo(); });'),
 ('    const auto moments = momentsOfContainers(psDump, statDump, printStepInfo, computed);','    tracking_timing::Region outputProfile(tracking_timing::Stage::OutputMoments);\n    const auto moments = momentsOfContainers(psDump, statDump, printStepInfo, computed);\n    outputProfile.switchTo(tracking_timing::Stage::OutputLog);'),
 ('    if (anyLogged || statDump) {','    outputProfile.stop();\n    if (anyLogged || statDump) {'),
 ('    const auto moments = momentsOfContainers(psDump, statDump, false, computed);','    tracking_timing::Region outputProfile(tracking_timing::Stage::OutputMoments);\n    const auto moments = momentsOfContainers(psDump, statDump, false, computed);\n    outputProfile.switchTo(tracking_timing::Stage::OutputFields);'),
 ('    if (statDump) {\n        const int reportedBinCount','    outputProfile.switchTo(tracking_timing::Stage::OutputWrite);\n    if (statDump) {\n        const int reportedBinCount'),
])
edit('src/Algorithms/CyclotronProbeRecorder.cpp',[
 ('#include "Algorithms/CyclotronProbeRecorder.h"','#include "Algorithms/CyclotronProbeRecorder.h"\n#include "Utilities/TrackingTiming.h"'),
 ('        Kokkos::deep_copy(count, std::size_t(0));','        tracking_timing::Region profile(tracking_timing::Stage::ProbeReset);\n        Kokkos::deep_copy(count, std::size_t(0));\n        profile.switchTo(tracking_timing::Stage::ProbeKernel);'),
 ('        MPI_Allreduce(MPI_IN_PLACE, &invalid,','        profile.switchTo(tracking_timing::Stage::ProbeValidate);\n        MPI_Allreduce(MPI_IN_PLACE, &invalid,'),
 ('        const auto n    = Kokkos::create_mirror_view_and_copy','        profile.switchTo(tracking_timing::Stage::ProbeCopy);\n        const auto n    = Kokkos::create_mirror_view_and_copy'),
 ('        for (std::size_t i = 0; i < n; ++i) {','        profile.switchTo(tracking_timing::Stage::ProbeRecords);\n        for (std::size_t i = 0; i < n; ++i) {'),
])
edit('src/SpaceCharge/FFT2D5/FFT2D5Poisson.h',[
 ('#include "Ippl.h"','#include "Ippl.h"\n#include "Utilities/TrackingTiming.h"'),
])
edit('src/SpaceCharge/FFT2D5/FFT2D5Poisson.cpp',[
 ('    opalx::spacecharge::fft2d5_detail::registerTimers();','    opalx::spacecharge::fft2d5_detail::registerTimers();\n    tracking_timing::initialize();'),
 ('            const bool resizeFields','            const tracking_timing::Region profile(tracking_timing::Stage::PlanInitial);\n            const bool resizeFields'),
 ('    Kokkos::deep_copy(electric.getView(), Vector3_t(0.));','    tracking_timing::Region resetProfile(tracking_timing::Stage::PoissonBatchReset);\n    Kokkos::deep_copy(electric.getView(), Vector3_t(0.));'),
 ('    if (occupied.empty()) return;','    resetProfile.stop();\n    if (occupied.empty()) return;'),
 ('            const heffte::box3d<long long> inbox(','            const tracking_timing::Region profile(tracking_timing::Stage::PlanBuffers);\n            const heffte::box3d<long long> inbox('),
 ('void FFT2D5Poisson::copyOccupiedSlices(std::span<const size_t> occupied) {','void FFT2D5Poisson::copyOccupiedSlices(std::span<const size_t> occupied) {\n    const tracking_timing::Region profile(tracking_timing::Stage::PoissonSlices);'),
 ('    } else if (!localMPI) {','    } else if (!localMPI) {\n        const tracking_timing::Region profile(tracking_timing::Stage::PoissonGreen);'),
 ('    if (!batchXRows_m.contains(count)) {','    tracking_timing::recordBatch(count, batchXRows_m.contains(count));\n    if (!batchXRows_m.contains(count)) {'),
 ('            // Keep only the full batch','            const tracking_timing::Region profile(count == batchCapacity_m ? tracking_timing::Stage::PlanFull : tracking_timing::Stage::PlanTail);\n            // Keep only the full batch'),
])
edit('src/SpaceCharge/FFT2D5/FFT2D5Algorithm.hpp',[
 ('            Kokkos::deep_copy(e3d, Vector3D_t(0.));','            tracking_timing::Region profile(tracking_timing::Stage::PoissonReset);\n            Kokkos::deep_copy(e3d, Vector3D_t(0.));\n            profile.switchTo(tracking_timing::Stage::PoissonFlags);'),
 ('            Kokkos::parallel_for(\n                    "Solve2d5::solvePoissons::occupancy",','            profile.switchTo(tracking_timing::Stage::PoissonOccupancy);\n            Kokkos::parallel_for(\n                    "Solve2d5::solvePoissons::occupancy",'),
 ('            auto occupiedHost =','            profile.switchTo(tracking_timing::Stage::PoissonHost);\n            auto occupiedHost ='),
 ('            bool batched = false;','            profile.stop();\n            bool batched = false;'),
 ('                    std::vector<size_t> occupied;','                    tracking_timing::Region selectProfile(tracking_timing::Stage::PoissonSelect);\n                    std::vector<size_t> occupied;'),
 ('                    fieldStorage_m->solveBatchedSlices(occupied);','                    selectProfile.stop();\n                    fieldStorage_m->solveBatchedSlices(occupied);'),
 ('            setTransverseFieldGhosts();','            tracking_timing::timed(tracking_timing::Stage::PoissonGhost, [&] { setTransverseFieldGhosts(); });'),
])
