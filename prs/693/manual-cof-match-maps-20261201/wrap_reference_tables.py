"""Contain wide reference tables without changing their rows or captions."""
from pathlib import Path
import re
ROOT=Path('/Users/adelmann/git/opalx-manual')
for name in ('user-guide/beam-distributions.qmd','user-guide/field-solver/index.qmd','reference/file-formats.qmd'):
 p=ROOT/name;lines=p.read_text().splitlines(keepends=True);out=[];i=0;n=0;fenced=False
 while i<len(lines):
  if lines[i].startswith('```'):fenced=not fenced
  if not fenced and lines[i].startswith('|') and i+1<len(lines) and re.fullmatch(r'[| :\-]+\n?',lines[i+1]):
   j=i
   while j<len(lines) and lines[j].startswith('|'):j+=1
   # Quarto table attributes must remain attached to their table, inside the wrapper.
   k=j
   while k<len(lines) and not lines[k].strip():k+=1
   if k<len(lines) and lines[k].startswith(': {tbl-colwidths='):j=k+1
   previous=next((line for line in reversed(out) if line.strip()),'')
   if '.table-responsive' in previous:out.extend(lines[i:j])
   else:
    n+=1;out.append(f'::: {{.table-responsive tabindex="0" role="region" aria-label="Reference table {n}"}}\n');out.extend(lines[i:j]);out.append(':::\n')
   i=j
  else:out.append(lines[i]);i+=1
 p.write_text(''.join(out));print(name,n,'table wrappers')
