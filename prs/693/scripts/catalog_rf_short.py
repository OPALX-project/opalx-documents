#!/usr/bin/env python3
"""Refresh only the current RF deck's asset records and checksums."""
from pathlib import Path
import hashlib,json

R=Path(__file__).resolve().parents[1];repo=R.parent.parent
data=R/'data/rf-production-60kv-20261127'
owned=['xxx-short.tex','xxx-short.pdf','xxx-short-readme.md','beamer-handoff.md',
       'generated/short-rf-comparison.tex','generated/short-full10-comparison.tex','data/short-presentation-qa.json',
       'generated/short-naff-comparison.tex','generated/short-naff-norf-comparison.tex','generated/short-naff-paired-summary.tex']
owned += ['figures/opalx-rf-60kv-%s.pdf'%e for e in [50,70,90]]
owned += ['figures/opalx-rf-full10-%s.pdf'%e for e in [50,70,90]]
owned += ['figures/opalx-naff-full10-%s.pdf'%e for e in [50,70,90]]
owned += ['figures/naff-paired-frequency-differences.pdf']
owned += [str(p.relative_to(R))for p in sorted(data.rglob('*'))if p.is_file()and p.name!='checksums.sha256']
owned += [str(p.relative_to(R))for p in sorted((R/'data/full10-20261128').rglob('*'))if p.is_file()]
owned += [str(p.relative_to(R))for p in sorted((R/'data/naff-full10-20261128').rglob('*'))if p.is_file()]
owned += [str(p.relative_to(R))for p in sorted((R/'figures/timing').rglob('*'))if p.is_file()]
owned += [str(p.relative_to(R))for p in sorted((R/'drafts/before-rf-production-20261128').rglob('*'))if p.is_file()]
owned += [str(p.relative_to(R))for p in sorted((R/'drafts/before-naff-20261128').rglob('*'))if p.is_file()]
code=['scripts/update_short_rf.py','scripts/update_short_full10.py','scripts/catalog_rf_short.py',
      'scripts/analyze_rf_production.py','scripts/analyze_full10.py','scripts/plot_timing_dat.py',
      'scripts/update_short_naff.py','scripts/analyze_naff_full10.py','scripts/analyze_naff_full10.sbatch','scripts/check_naff_controls.py']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in owned+code:assert (R/name).is_file(),name
checksum=data/'checksums.sha256'
checksum.write_text(''.join('%s  %s\n'%(sha(R/name),name)for name in owned+code))
owned.append(str(checksum.relative_to(R)))
manifest=repo/'manifest.yml';text=manifest.read_text()
for name in owned:
    destination='prs/693/'+name
    snapshot=name.startswith('drafts/')
    # Stable PR-local filenames are explicitly requested. Keep their creation
    # date with PR-archive context rather than applying year-directory rules.
    values=dict(title=('Preserved earlier deck - 'if snapshot else 'RF and no-RF benchmark - ')+name,
        date='2026-11-28 (PR #693 archive)',category='prs',
        source=('Earlier short deck preserved before the update named by its snapshot directory.'if snapshot else
        'LUMI RF24065128/29/30,noRF24039424/25/26; DBA NAFF refits24092607,custom full-run24090654,eight-turn24088871; same OPALX f8ac63538915. Zhou DOI10.1103/q1xb-z29j, Fig6 hull CC BY4.0.'),
        destination=destination,
        description=('Exact pre-update user source/PDF/support record.'if snapshot else
        'PR693 archive: eight-page full-run NAFF/custom/Zhou comparison, exact method,native runtime,NAFF KV footprints and paired-particle differences. Preserves previous custom/eight-turn evidence. Standalone timing histogram/profile excluded from deck.'),
        status='experimental',sha256=sha(R/name))
    block='\n'.join(('  - 'if i==0 else'    ')+key+': '+json.dumps(value,ensure_ascii=False)
                    for i,(key,value)in enumerate(values.items()))+'\n\n'
    token='    destination: '+json.dumps(destination)+'\n'
    if token in text:
        at=text.index(token);start=text.rfind('\n  - title:',0,at)+1
        end=text.find('\n  - title:',at);end=len(text)if end<0 else end+1
        assert start>0 and text[start:at].startswith('  - title:')
        text=text[:start]+block+text[end:]
    else:text=text.rstrip()+'\n\n'+block
manifest.write_text(text.rstrip()+'\n')
print('Cataloged %s RF presentation assets; %s scripts covered by the checksum file.'%(len(owned),len(code)))
