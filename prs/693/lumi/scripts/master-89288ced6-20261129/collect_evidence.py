#!/usr/bin/env python3
"""Collect small benchmark evidence; leave bulk trajectories and tune CSVs on LUMI."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

root = Path(sys.argv[1]).resolve()
archive = Path(sys.argv[2])
state = json.loads((root / 'pipeline-state.json').read_text())
assert state['status'] == 'COMPLETE'
result = root / 'analysis/results/naff-comparison'
report = json.loads((result / 'comparison-summary.json').read_text())
assert report['status'] == 'PASS' and len(report['comparison']) == 3
files = set()
for name in ['pipeline-state.json', 'baseline-results.json', 'baseline-timing.csv',
             'smoke-validation.json', 'smoke-timing.csv', 'build-validation.json',
             'baseline-request.json', 'source-provenance.json',
             'dependency-provenance.json', 'pipeline.sha256', 'workflow.sha256',
             'pipeline.py', 'pipeline.sbatch', 'analyze_baseline_naff.py',
             'reference.sha256', 'collect_evidence.py']:
    path = root / name
    assert path.is_file(), str(path)
    files.add(path)
for path in result.rglob('*'):
    if path.is_file() and path.name not in ['particle-tunes.csv.gz', 'paired-particle-tunes.csv.gz']:
        assert path.stat().st_size < 20_000_000, str(path)
        files.add(path)
files.update(p for p in (root / 'logs').glob('*24122800*') if p.is_file())
manifest = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(files)}
with tarfile.open(str(archive), 'w:gz') as tar:
    for path in sorted(files):
        tar.add(str(path), arcname=str(path.relative_to(root)), recursive=False)
    payload = (json.dumps(manifest, indent=2) + '\n').encode()
    info = tarfile.TarInfo('evidence-sha256.json')
    info.size = len(payload)
    tar.addfile(info, io.BytesIO(payload))
print(json.dumps({'archive': str(archive), 'files': len(files),
                  'bytes': archive.stat().st_size,
                  'sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}))
