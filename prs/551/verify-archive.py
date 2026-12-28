#!/usr/bin/env python3
"""Validate only prs/551 without altering unrelated document assets."""
import hashlib
import json
from pathlib import Path
import subprocess

P = Path(__file__).resolve().parent
REPO = P.parents[1]
PREFIX = 'prs/551/'


def main():
    result = subprocess.run(
        ['ruby', '-rjson', '-ryaml', '-e',
         'puts JSON.generate(YAML.safe_load(File.read(ARGV[0]), permitted_classes: [], aliases: false))',
         str(REPO/'manifest.yml')], check=True, capture_output=True, text=True)
    data = json.loads(result.stdout)
    assets = [a for a in data['assets'] if a['destination'].startswith(PREFIX)]
    indexed = {a['destination']: a for a in assets}
    assert len(indexed) == len(assets), 'Duplicate catalogue entries'
    actual = {str(p.relative_to(REPO)) for p in P.rglob('*')
              if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
    assert actual == set(indexed), f'Missing/extra catalogue entries: {actual ^ set(indexed)}'
    for path, asset in indexed.items():
        assert path == path.lower() and ' ' not in path, path
        assert asset['category'] == 'prs'
        digest = hashlib.sha256((REPO/path).read_bytes()).hexdigest()
        assert digest == asset['sha256'], path
        if Path(path).suffix in {'.zip', '.pdf'}:
            attr = subprocess.run(['git', 'check-attr', 'filter', '--', path],
                                  cwd=REPO, check=True, capture_output=True, text=True)
            assert attr.stdout.rstrip().endswith(': lfs'), path
    inventory = json.loads((P/'archive-inventory.json').read_text())
    for record in inventory['records']:
        archive = P/record['destination']
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == record['archive_sha256']
    print(f'Validated {len(assets)} issue551 assets, source inventory and Git LFS coverage.')


if __name__ == '__main__':
    main()
