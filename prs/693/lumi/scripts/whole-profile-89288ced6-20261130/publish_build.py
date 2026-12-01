#!/usr/bin/env python3
"""Pin a fresh HIP executable only after the build job's checks passed."""
from pathlib import Path
import hashlib,json,os,shutil,re
ROOT=Path(__file__).resolve().parent


def main():
    local=json.loads((ROOT/'local-test-results.json').read_text());assert local['status']=='PASS'
    rows=[]
    for folder in sorted((ROOT/'build-validation').iterdir()):
        log=(folder/'run.log').read_text()
        assert '[  PASSED  ]'in log and not re.search(r'\[\s*FAILED\s*\]',log),str(folder)
        ranks=int(re.search(r'-n([124])-',folder.name)[1])
        summaries=re.findall(r'\[=+\]\s+\d+ tests? from .*? ran\.',log)
        assert len(summaries)==ranks,(folder,len(summaries),ranks)
        rows.append(folder.name)
    assert len(rows)==71
    exe=ROOT/'bin/opalx';exe.parent.mkdir(exist_ok=True)
    candidate=next(p for p in [ROOT/'build/bin/opalx',ROOT/'build/src/opalx']if p.is_file())
    shutil.copyfile(candidate,exe);exe.chmod(0o750)
    sha=hashlib.sha256(exe.read_bytes()).hexdigest()
    source=json.loads((ROOT/'source-provenance.json').read_text())
    frozen=json.loads((ROOT/'reference-rf-request.json').read_text())
    request=dict(source_head=source['opalx_head'],source_fingerprint=source['source_fingerprint'],
        ippl_head=source['ippl_head'],executable=str(exe),binary_sha256=sha,inputs=frozen['inputs'],smokes=[],production=[])
    (ROOT/'baseline-request.json').write_text(json.dumps(request,indent=2)+'\n')
    link=ROOT/'analysis/rf-smoke-request-20261127.json'
    if not link.exists():link.symlink_to('../baseline-request.json')
    report=dict(status='PASS',job=os.environ['SLURM_JOB_ID'],binary_sha256=sha,executable=str(exe),
        source_fingerprint=source['source_fingerprint'],tests=rows)
    (ROOT/'build-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':main()
