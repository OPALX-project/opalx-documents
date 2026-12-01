#!/usr/bin/env python3
"""Read-only check of shared source pins and the working reference LAPACK."""
from pathlib import Path
import subprocess,json,hashlib,argparse
ROOT=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser();p.add_argument('--record',action='store_true');args=p.parse_args()
    requirements=json.loads((ROOT/'dependency-requirements.json').read_text());report=dict(git=[],libraries={})
    for item in requirements['git_dependencies']:
        actual=subprocess.check_output(['git','-C',item['path'],'rev-parse','HEAD'],universal_newlines=True).strip()
        assert actual==item['head'],(item['name'],actual,item['head'])
        patch=subprocess.check_output(['git','-C',item['path'],'diff','--binary'])
        report['git'].append(dict(item,verified_head=actual,working_diff_sha256=hashlib.sha256(patch).hexdigest()))
    for name in requirements['required_paths']:assert Path(name).is_dir(),name
    header=ROOT/requirements['frozen_kokkoskernels_path']/'batched/dense/impl/KokkosBatched_Getrf_Serial_Internal.hpp'
    assert hashlib.sha256(header.read_bytes()).hexdigest()==requirements['required_getrf_sha256']
    for name in ['liblapacke.a','liblapack.a','libblas.a']:
        f=Path(requirements['reference_lapack_prefix'])/name
        report['libraries'][str(f)]=hashlib.sha256(f.read_bytes()).hexdigest()
    if args.record:(ROOT/'dependency-provenance.json').write_text(json.dumps(report,indent=2)+'\n')
    else:
        old=json.loads((ROOT/'dependency-provenance.json').read_text());assert old==report,'Shared dependencies changed after preparation'
    print(json.dumps(dict(status='PASS',git_pins=len(report['git']),reference_libraries=len(report['libraries']))))


if __name__=='__main__':main()
