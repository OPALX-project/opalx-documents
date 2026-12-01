"""Verify the deduplicated archive or reconstruct one original workflow layout."""
from pathlib import Path
import argparse
import hashlib
import json

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
digest = lambda data: hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--case')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--relocate', action='store_true', help='Relocate Python/shell/Slurm workflow paths only; keep native input bytes unchanged')
    args = parser.parse_args()
    manifest = json.loads((HERE / 'manifest.json').read_text())
    cases = {row['id']: row for row in manifest['cases']}
    if args.list:
        for name, row in cases.items():
            print(name, row['root'])
    if args.verify:
        unique = {row['stored']: row['sha256'] for row in manifest['files']}
        for name, expected in unique.items():
            assert digest((REPO / name).read_bytes()) == expected, name
        print(f'PASS: {len(unique)} unique files, {len(manifest["files"])} logical records')
    if args.case:
        if args.case not in cases or args.output is None:
            parser.error('Choose a listed case and --output directory')
        target = args.output.resolve()
        original = cases[args.case]['root']
        assert str(target) != original, 'Use a fresh directory, not the immutable original'
        receipt = []
        for row in manifest['files']:
            if row['case'] != args.case:
                continue
            relative = Path(row['path'])
            assert not relative.is_absolute() and '..' not in relative.parts
            data = (REPO / row['stored']).read_bytes()
            assert digest(data) == row['sha256'], row['stored']
            if args.relocate and relative.suffix in {'.py', '.sh', '.sbatch'}:
                data = data.decode().replace(original, str(target)).encode()
            destination = target / relative
            if destination.exists() and destination.read_bytes() != data:
                raise FileExistsError(f'Refusing to overwrite {destination}')
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            receipt.append(dict(path=str(relative), archived_sha256=row['sha256'],
                                materialized_sha256=digest(data)))
        (target / 'logs').mkdir(exist_ok=True)
        for case in target.glob('emittance-*'):
            if not case.is_dir():
                continue
            outputs = case / 'outputs'
            outputs.mkdir(exist_ok=True)
            for name in ['lattice.in', case.name + '-particles.dat']:
                if (target / name).is_file() and not (outputs / name).exists():
                    (outputs / name).symlink_to('../../' + name)
        # Workflow paths change only on explicit relocation. Source and physical
        # input manifests retain their original hashes.
        if args.relocate:
            for sums in target.rglob('workflow.sha256'):
                lines = []
                for line in sums.read_text().splitlines():
                    _, name = line.split('  ', 1)
                    path = sums.parent / name
                    if not path.is_file():
                        raise FileNotFoundError(f'Copy frozen source/overlay dependencies first: {path}')
                    lines.append(f'{digest(path.read_bytes())}  {name}\n')
                sums.write_text(''.join(lines))
        (target / 'archive-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        print(f'Restored {len(receipt)} files in {target}; no command or job was executed')


if __name__ == '__main__':
    main()
