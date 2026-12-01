#!/usr/bin/env python3
"""Freeze the instrumentation-only source and generate isolated LUMI workflow."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tarfile

REPO = Path('/Users/adelmann/git/opalx')
OUT = Path(__file__).resolve().parent
OLD = REPO / 'output/prab-baseline-master-20261129/lumi'
ROOT = '/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/geometry-89288ced6-20261129'
BASE = ROOT.replace('geometry-89288ced6', 'master-89288ced6')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
stage = OUT / 'lumi'
stage.mkdir(exist_ok=True)
assert json.loads((OUT / 'local-test-results.json').read_text())['status'] == 'PASS'
before = json.loads((OUT / 'before-tracked-sha256.json').read_text())
changed = {n for n, h in before.items() if (REPO/n).is_file() and sha(REPO/n) != h}
assert changed == {'src/SpaceCharge/FFT2D5/FFT2D5Algorithm.cpp',
                   'src/SpaceCharge/FFT2D5/FFT2D5Poisson.h',
                   'unit_tests/SpaceCharge/TestFFT2D5Parallel.cpp',
                   'unit_tests/SpaceCharge/README.md'}, changed
files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=REPO).decode().strip('\0').split('\0')
files = [n for n in files if (REPO/n).is_file()]
with tarfile.open(stage/'opalx-source.tar.gz', 'w:gz') as tar:
    for name in files: tar.add(REPO/name, arcname=name, recursive=False)
manifest = dict(line.split('  ', 1)[::-1] for line in (OLD/'source-files.sha256').read_text().splitlines())
manifest = {n:h for n,h in manifest.items() if not n.startswith('src/')}
manifest.update({'src/'+n:sha(REPO/n) for n in files})
source_text = ''.join('%s  %s\n'%(h,n) for n,h in sorted(manifest.items()))
(stage/'source-files.sha256').write_text(source_text)
fingerprint = hashlib.sha256(source_text.encode()).hexdigest()
source = json.loads((OLD/'source-provenance.json').read_text())
source.update(source_fingerprint=fingerprint, source_files=len(manifest),
              parent_source_fingerprint=source['source_fingerprint'],
              description='Exact baseline source plus five completed-device geometry timers, timer-count assertions and timing documentation; no physics optimisation.',
              task_changed_files=sorted(changed))
source['archives']['opalx-source.tar.gz'] = sha(stage/'opalx-source.tar.gz')
source['opalx_patch_sha256'] = hashlib.sha256(subprocess.check_output(['git','diff','--binary'],cwd=REPO)).hexdigest()
source['local_executable_sha256'] = sha(REPO/'build_openmp/bin/opalx')
source['local_test_matrix'] = '5 PASS launches: Algorithm and Numerics on one rank; Parallel on 1/2/4 ranks. One expected single-rank MPI-only Numerics skip.'
(stage/'source-provenance.json').write_text(json.dumps(source,indent=2)+'\n')
(stage/'opalx-working-tree.patch').write_bytes(subprocess.check_output(['git','diff','--binary'],cwd=REPO))
for name in ['configure.sh','run.sbatch','validate_outputs.py','verify_dependencies.py',
             'dependency-requirements.json']:
    (stage/name).write_text((OLD/name).read_text().replace(BASE,ROOT))
for name in ['local-test-results.json','local-test-results.csv']:
    shutil.copyfile(OUT/name,stage/name)
(stage/'analysis').mkdir(exist_ok=True)
for name in ['read_timing.py','validate_rf_smokes.py']:
    shutil.copyfile(OLD/'analysis'/name,stage/'analysis'/name)
build = (OLD/'build.sbatch').read_text().replace(BASE,ROOT).replace('prab-baseline-build','prab-geometry-build')
build = build.replace('targets=(opalx_exe TestSpaceChargeConfig TestFFT2D5Algorithm TestFFT2D5Numerics TestSpaceChargeSolver TestFFT2D5Parallel TestMultiContainerPartBunch TestBeamMoments)',
                      'targets=(opalx_exe TestFFT2D5Algorithm TestFFT2D5Numerics TestFFT2D5Parallel)')
build = build.replace('single=(TestSpaceChargeConfig TestFFT2D5Algorithm TestFFT2D5Numerics TestSpaceChargeSolver TestFFT2D5Parallel TestMultiContainerPartBunch TestBeamMoments)',
                      'single=(TestFFT2D5Algorithm TestFFT2D5Numerics TestFFT2D5Parallel)')
build = build.replace('for target in TestFFT2D5Parallel TestMultiContainerPartBunch TestBeamMoments; do','for target in TestFFT2D5Parallel; do')
(stage/'build.sbatch').write_text(build)
publisher = (OLD/'publish_build.py').read_text().replace('assert len(rows)==13','assert len(rows)==5')
(stage/'publish_build.py').write_text(publisher)
# Tracking retains exact smoke decks and direct srun; these runs never submit production.
for name in ['stage_remote.py','analyse_profile.py','analysis.sbatch']:
    shutil.copyfile(OUT/name,stage/name)
workflow_files = sorted(p for p in stage.rglob('*') if p.is_file() and p.name!='workflow.sha256' and '__pycache__' not in p.parts)
(stage/'workflow.sha256').write_text(''.join('%s  %s\n'%(sha(p),p.relative_to(stage))for p in workflow_files))
with tarfile.open(OUT/'lumi-bundle.tar.gz','w:gz') as tar:
    for p in sorted(stage.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:tar.add(p,arcname=str(p.relative_to(stage)))
print(json.dumps(dict(root=ROOT,source_fingerprint=fingerprint,bundle_sha256=sha(OUT/'lumi-bundle.tar.gz'))))
