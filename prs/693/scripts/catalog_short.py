#!/usr/bin/env python3
"""Catalog only this Beamer task's assets; preserve other PR records verbatim."""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parents[1];repo=HERE.parent.parent;manifest=repo/'manifest.yml'
owned=set(['xxx-short.tex', 'xxx-short.pdf', 'xxx-short-readme.md', 'generated/short-windows.tex', 'generated/short-paper.tex', 'data/short-presentation-qa.json', 'beamer-handoff.md'])
owned.update(['data/zhou-fig6-digitized-hulls.csv','data/zhou-fig6-hull-provenance.json','data/max-y-power-verification.json']+[f'figures/opalx-{e}-footprint-hull.{ext}' for e in [50,70,90] for ext in ['pdf','png']])
owned.update([f'data/max-depression-slices-{e}.csv' for e in [50,70,90]])
text=manifest.read_text();blocks=[]
for rel in sorted(owned):
    p=HERE/rel;assert p.is_file(),rel
    destination=str(p.relative_to(repo));digest=hashlib.sha256(p.read_bytes()).hexdigest()
    quoted=json.dumps(destination)
    if '    destination: '+quoted+'\n' in text:
        pattern=r'(' +re.escape('    destination: '+quoted+'\n')+r'(?:(?!  - title:).)*?    sha256: ")[0-9a-f]+(")'
        text,n=re.subn(pattern,lambda m:m[1]+digest+m[2],text,flags=re.S);assert n==1,(destination,n)
        continue
    # Existing repository PR-local entries use null dates; actual creation is in provenance.json.
    values={'title':'Compact OPALX benchmark - '+rel,'date':None,'category':'prs','source':'Created 2026-11-25 from completed LUMI PR693 cases23987185-23987190, analysis23987191 and window refits24015477; paper DOI10.1103/q1xb-z29j and PyFFA2cca56b5.','destination':destination,'description':'PR-local presentation source, verified result data, generated table or figure; adopted parameters and the median-versus-endpoint limitation are explicit. No new tracking simulation for the turn-window tables.','status':'experimental','sha256':digest}
    lines=[]
    for i,(key,value) in enumerate(values.items()):
        prefix='  - ' if i==0 else '    '
        lines.append(prefix+key+': '+('null' if value is None else json.dumps(value,ensure_ascii=False)))
    blocks.append('\n'.join(lines))
if blocks:text=text.rstrip()+'\n\n'+'\n\n'.join(blocks)+'\n'
manifest.write_text(text)
print('Cataloged {} Beamer assets; added {} new entries'.format(len(owned),len(blocks)))
