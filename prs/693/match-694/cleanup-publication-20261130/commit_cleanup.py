"""Stage independent cleanup topics without modifying the tested working files."""
from pathlib import Path
import subprocess
import re
root=Path('/Users/adelmann/git/opalx-match')
evidence=Path('/Users/adelmann/git/opalx-documents/prs/693/match-694/cleanup-publication-20261130')
stage1=evidence.parent/'review-cleanup-20261130/stage1-source'

def git(*args,input=None):
 return subprocess.check_output(['git',*args],cwd=root,input=input)
def baseline(path):
 return git('show','53aaf57c0:'+path).decode()
def final(path): return (root/path).read_text()
def stage(path,content=None):
 if content is None: content=final(path)
 blob=git('hash-object','-w','--stdin',input=content.encode()).decode().strip()
 git('update-index','--add','--cacheinfo','100644',blob,path)
def commit(title,body):
 git('diff','--cached','--check')
 git('commit','-m',title,'-m',body)
 sha=git('rev-parse','HEAD').decode().strip()
 with (evidence/'commits.tsv').open('a') as f:f.write(sha+'\t'+title+'\n')
 print(sha,title,flush=True)

assert not git('diff','--cached','--name-only').strip()
# 1 + 5: the already validated standalone writer snapshot.
for p in sorted(stage1.rglob('*')):
 if p.is_file(): stage(str(p.relative_to(stage1)),p.read_text())
commit('Share protected atomic result publication between COF and MATCH',
 'Reject OUTPUT aliases of the main input and completed CALL files before numerical work and publication. Preserve replacement mode/group and normal creation permissions using short exclusive temporary names. Add MATCH alias, permissions and failure regressions. Combined cleanup validation: Release and Debug 211/211 CTest targets pass, including MPI; see PR #699 for results.')
# 6: no test-only prototype includes until their separate move.
for p in ('src/Algorithms/TransverseKvMatcher.h','src/Algorithms/TransverseKvMatcher.cpp','src/Track/MatchCmd.cpp'):stage(p)
p='unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp'
stage(p,final(p).replace('"support/FiniteBunchTransport.h"','"Algorithms/SpaceChargeTransport.h"'))
commit('Return accepted KV diagnostics instead of repeating the eigensolve',
 'Return the fresh verification diagnostics from TransverseKvMatcher in x/y order and its accepted numerical scales. MATCH reports them directly and broadcasts the returned emittances. Extend NS and reversed-phase-order regressions; keep the fresh verification and convergence criteria unchanged.')
# 7: prepare sampling once; defer lattice validation and population-dispatch changes.
for p in ('src/Algorithms/MatchedDistributionCovariance.cpp','src/Algorithms/MatchedDistributionCovariance.h','src/Distribution/Kv.cpp','src/Distribution/Kv.h','src/Track/TrackRun.h','unit_tests/Algorithms/TestMatchedCovariance.cpp'):stage(p)
p='src/Track/TrackRun.cpp'
s=final(p).replace('    if (Track::block->initialOrbit)\n        Track::block->initialOrbit->validateLattice(*Track::block->use->fetchLine());\n','')
stage(p,s)
p='unit_tests/Distribution/TestKv.cpp'; s=baseline(p)
s=s.replace('Kv sampler(pc, source, sigma, 1e-5, 2e-5);','Kv sampler(pc, MatchedDistributionCovariance::prepare(source, sigma, 1e-5, 2e-5));')
s=s.replace('(Kv(pc, source, sigma, 0, 2e-5))','(MatchedDistributionCovariance::prepare(source, sigma, 0, 2e-5))')
s=s.replace('(Kv(pc, source, bad, 1e-5, 2e-5))','(MatchedDistributionCovariance::prepare(source, bad, 1e-5, 2e-5))')
f=final(p); start=f.index('TEST_F(KvTest, PreparedFactor');end=f.index('TEST_F(KvTest,',start+8)
s=s.replace('TEST_F(KvTest, Shell',f[start:end]+'TEST_F(KvTest, Shell',1)
stage(p,s)
commit('Prepare validated MATCH sampling data before particle allocation',
 'Own the validated section projection, common-time covariance, KV shell factor and reference momentum in a prepared value. Reuse the projection inverse and pass the factor to KV without rebuilding it. Keep Gaussian and KV draws distinct. Equilibrated Cholesky can change sample roundoff; target covariance, shell law, RNG draws/seeds and numerical tolerances are unchanged. Add reconstruction, ownership, preallocation rejection and sampling regressions.')
# 2: instantaneous KV force must not be emission-gated.
for p in ('src/Algorithms/ParallelTracker.cpp','src/SpaceCharge/SpaceChargeAlgorithm.h','src/SpaceCharge/SpaceChargeSolver.h','src/SpaceCharge/Analytic3D/CoastingKvAlgorithm.h','src/SpaceCharge/Analytic3D/CoastingKvAlgorithm.cpp','unit_tests/Distribution/TestKv.cpp','unit_tests/SpaceCharge/TestSpaceChargeSolver.cpp'):stage(p)
commit('Apply instantaneous KV forces below the emission population threshold',
 'Move lazy population gating to the shared solver dispatch and bypass it for instantaneous KV, preserving PIC emission behavior. Reject unresolved positive-current transverse covariance explicitly. Test the independent nonzero four-particle force below MINBINEMITTED, empty MPI ranks and insufficient/collinear populations.')
# 4: retain prototype tests without shipping unintegrated APIs.
for p in ('src/Algorithms/SpaceChargeTransport.cpp','src/Algorithms/SpaceChargeTransport.h','unit_tests/Algorithms/CMakeLists.txt','unit_tests/Algorithms/TestCanonicalModes6D.cpp','unit_tests/Algorithms/TestDbaKvSpaceCharge.cpp','unit_tests/Algorithms/TestSpaceChargeTransport.cpp'):stage(p)
p='src/Algorithms/CMakeLists.txt';stage(p,final(p).replace('    ClosedOrbitInitialState.cpp\n',''))
for p in sorted((root/'unit_tests/Algorithms/support').glob('*')):stage(str(p.relative_to(root)))
for p in ('src/Algorithms/CanonicalModes6D.cpp','src/Algorithms/CanonicalModes6D.h'):git('update-index','--remove','--',p)
commit('Keep unintegrated 6D matching prototypes in test-only support',
 'Move CanonicalModes6D and finite-bunch covariance transport into a test-only library while retaining their numerical studies. Keep production coasting-KV reference slicing and chart support. Remove prototype code/header installation from the production library; the validated archive contains no prototype symbols.')
# 3: native value snapshot validation at the live lattice handoff.
for p in ('src/AbsBeamline/CyclotronSector.h','src/AbsBeamline/ElementBase.h','src/AbsBeamline/RBend.h','src/AbsBeamline/SBend.h','src/Fields/CyclotronSectorFieldMap.h','src/Algorithms/CMakeLists.txt','src/Algorithms/ClosedOrbitInitialState.h','src/Algorithms/ClosedOrbitInitialState.cpp','src/Track/CofCmd.cpp','src/Track/TrackCmd.cpp','src/Track/TrackRun.cpp','unit_tests/Algorithms/TestCyclotronMapCells.cpp','unit_tests/Track/TestMatchCmd.cpp'):stage(p)
# Include any formatting differences from the protected-writer snapshot.
for p in ('src/Utilities/CMakeLists.txt','src/Utilities/ResultJson.cpp','src/Utilities/ResultJson.h'):stage(p)
commit('Reject stale COF and MATCH launches after lattice configuration edits',
 'Capture ordered native lattice configuration at COF and compare at TRACK and RUN before allocation. Cover placement, nested order, apertures, magnetic coefficients, bend/fringe models and cyclotron map identity. Pin plain-memory map identity tokens without retaining device grids; unchanged occurrence cloning remains valid. Test same-name edits, fresh COF/MATCH recovery, stale TRACK rejection and map reload lifetime on one/two ranks.')
assert not git('diff','--name-only').strip(),git('diff','--name-only').decode()
assert not git('ls-files','--others','--exclude-standard').strip()
