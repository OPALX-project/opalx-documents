"""Archive rebuildable note sources and record final task state."""
from pathlib import Path
import json,zipfile,hashlib
HERE=Path(__file__).resolve().parent;PACK=HERE/'manual-package'
with zipfile.ZipFile(PACK/'match-examples-latex.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ('match-examples.tex','match-examples-body.tex','package-index.txt','manual-page.qmd'):
        z.write(PACK/name,name)
    for sub in ('tables','figures','reference'):
        for f in sorted((PACK/sub).rglob('*')):
            if f.is_file():z.write(f,str(f.relative_to(PACK)))
provenance=json.loads((HERE/'provenance.json').read_text())
provenance['final_tracking_policy']={'dba':'N=256, CHECKPOINTFREQ=0, default all-particle boundary refinement','other_cases':'N=4096, CHECKPOINTFREQ=1000000000, checkpoint-compatible fixed-step path; no checkpoint due'}
provenance['final_verification']='verification.json'
provenance['tune_verification']='tune-validation/summary.json'
provenance['supplemental_diagnostics']=['complete first-return cohorts collected with TURNS=2, using only first return','same-population DBA fixed-step accuracy control','finite-current MATCH FD/2, NS*2 and COF_DT/2 checks','Injector 2 TRACK_DT/2 checks, one rank, all four accepted current/energy combinations']
(HERE/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
(PACK/'publication-assets-sha256.json').write_text(json.dumps({name:hashlib.sha256((PACK/name).read_bytes()).hexdigest() for name in ('match-examples.pdf','match-examples-inputs.zip','match-examples-latex.zip','results.csv','tunes.csv','dba-kv-tune-scan.zip','dba-kv-comparison.csv','dba-kv-reference-2p5mm.csv','dba-kv-summary.json')},indent=2)+'\n')
print('Final source archive and publication hashes written.')
