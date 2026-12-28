#!/usr/bin/env python3
"""Catalogue this study and its archive-index updates; preserve other assets."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
REPO=ROOT.parents[1]


def main():
    manifest=REPO/'manifest.yml'
    response=subprocess.run(
        ['ruby','-rjson','-ryaml','-e',
         'puts JSON.generate(YAML.safe_load(File.read(ARGV[0]), permitted_classes: [], aliases: false))',
         str(manifest)],check=True,capture_output=True,text=True)
    existing={a['destination']:a for a in json.loads(response.stdout)['assets']}
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts
           and p.suffix!='.pyc']
    files += [ROOT/name for name in [
        'readme.md','handoff.md','run-checks.py','validity-support-state.md',
        'discussions/2026-12-04-validity-support-work.md',
        'discussions/codex-chat-2026-12-04.json','discussions/codex-chat-2026-12-04.md']]
    text=manifest.read_text()
    updates,added=0,[]
    for path in sorted(set(files)):
        dest=str(path.relative_to(REPO))
        assert dest==dest.lower() and ' ' not in dest
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if dest in existing:
            pattern=r'(?m)^    destination: (?:"'+re.escape(dest)+r'"|'+re.escape(dest)+r')\s*$'
            match=re.search(pattern,text)
            assert match,dest
            end=text.find('\n  - ',match.end())
            if end<0:end=len(text)
            block=text[match.start():end]
            old=existing[dest]['sha256']
            replacement,n=re.subn(r'(?m)^    sha256: "?'+old+r'"?\s*$',
                                  '    sha256: '+json.dumps(digest),block,count=1)
            assert n==1,dest
            text=text[:match.start()]+replacement+text[end:]
            updates+=1
        else:
            asset=dict(title='Issue 551 validity/support study — '+str(path.relative_to(ROOT)),
                       date=None,category='prs',
                       source='User-approved standalone validity/support work, 2026-12-04; fixed profile from the issue551 reproduction bundle and archived Maxwell candidate.',
                       destination=dest,
                       description='Provisional numerical scope, analytical bounds, reproducible validation or discussion record. Production OPALX unchanged.',
                       status='experimental',sha256=digest)
            lines=[]
            for i,(key,value) in enumerate(asset.items()):
                lines.append(('  - ' if i==0 else '    ')+key+': '+
                             ('null' if value is None else json.dumps(value,ensure_ascii=False)))
            added.append('\n'.join(lines))
    manifest.write_text(text.rstrip()+'\n\n'+'\n\n'.join(added)+'\n')
    print(f'Updated {updates} catalogue hashes; added {len(added)} study assets.')


if __name__=='__main__':
    main()
