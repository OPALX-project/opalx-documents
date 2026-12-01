"""Complete the distribution/solver/schema references needed by MATCH."""
from pathlib import Path
import json
ROOT=Path('/Users/adelmann/git/opalx-manual');HERE=Path(__file__).resolve().parent
changes=json.loads((HERE/'changes.json').read_text())
def edit(path,old,new,reason):
 p=ROOT/path;s=p.read_text();assert s.count(old)==1,(path,old[:80],s.count(old));p.write_text(s.replace(old,new))
 changes.append({'id':f'CM-{len(changes)+1:02d}','path':path,'original':old,'replacement':new,'reason':reason,'status':'applied','authorization':'User-authorized scoped manual update and local render'})
edit('user-guide/beam-distributions.qmd', '''OPALX accepts exactly `UNIFORM`, `GAUSS`, `MULTIVARIATEGAUSS`, `FLATTOP`,
`OPALFLATTOP`, `FROMFILE`, and `EMITTEDFROMFILE`.''','''OPALX accepts `UNIFORM`, `GAUSS`, `MULTIVARIATEGAUSS`, `FLATTOP`,
`OPALFLATTOP`, `FROMFILE`, `EMITTEDFROMFILE`, and the matched transverse `KV`
sampler. `KV` requires a named MATCH result; it is not the spatial `UNIFORM`
ellipsoid.''','Register the implemented eighth type without conflating classical KV and a 3D uniform distribution.')
edit('user-guide/beam-distributions.qmd','Selects one of the seven types above.','Selects one of the eight types above.','Keep type count consistent.')
edit('user-guide/beam-distributions.qmd','| `CORR` | empty array | `MULTIVARIATEGAUSS` | Fifteen off-diagonal correlation coefficients. |','''| `CORR` | empty array | `MULTIVARIATEGAUSS` | Fifteen off-diagonal correlation coefficients; overwritten when `MOMENTS` is supplied. |
| `MOMENTS` | omitted | `MULTIVARIATEGAUSS`, `KV` | Named MATCH result, resolved at TRACK setup. Replaces transverse widths and all correlation inputs; retains positive finite `SIGMAZ` [m] and `SIGMAPZ` [p/(mc)]. See [matched launch](matching.qmd#match-distribution-launch). |''','Expose MOMENTS and distinguish user widths from matched transverse covariance.')
edit('user-guide/beam-distributions.qmd','''### `FLATTOP` {#flattop}''','''### `KV` {#kv}

`KV` samples a transverse four-dimensional shell whose second moments come
from `MOMENTS`. Its transverse spatial projection is the uniform ellipse of
the coasting KV model. Longitudinal position and momentum are independent
uniform draws with the prescribed positive RMS widths; this is not a matched
longitudinal distribution.

```opal
+D: DISTRIBUTION, TYPE=KV, NPARTDIST=4096,
+    MOMENTS=MATCHED, SIGMAZ=1e-9, SIGMAPZ=1e-8;
```

The x/y plane emittances and correlations belong to MATCH, not to a new set of
sampler fit parameters. A KV MATCH requires a KV sampler and a KV field solver
with the same prescribed current. The one-fresh-bunch/source, instantaneous
injection and static magnetic RING restrictions are given in
[Transverse Matching](matching.qmd). Finite-sample covariance fluctuates;
the sampler does not whiten the particle cloud.

### `FLATTOP` {#flattop}'''.replace('\n+','\n'),'Document the KV shell law and link the full restrictions rather than repeating a second command reference.')
edit('user-guide/beam-distributions.qmd','- only `MULTIVARIATEGAUSS.CORR` affects correlations;','- without `MOMENTS`, only `MULTIVARIATEGAUSS.CORR` affects correlations; a matched launch replaces all user correlations with those prepared from MATCH;','The old blanket statement excludes the implemented covariance-driven samplers.')
edit('user-guide/field-solver/index.qmd','''Both manuals use `FIELDSOLVER` to connect a particle-mesh space-charge model
to tracking.''','''For particle-mesh backends, `FIELDSOLVER` connects the space-charge model
to tracking.''','Restrict the shared Poisson description to mesh backends.')
edit('user-guide/field-solver/index.qmd','''`FIELDSOLVER` selects the mesh Poisson backend and the space-charge mode used
by a tracking run.''','''`FIELDSOLVER` selects the space-charge model used by a tracking run: a mesh
Poisson backend or the restricted analytic coasting KV force.''','Include the analytic model without describing it as PIC.')
edit('user-guide/field-solver/index.qmd', '''OPALX deposits particle charge on one distributed mesh, solves Poisson's
equation, and interpolates the resulting field back to the particles:''','''The mesh backends deposit particle charge on a distributed mesh, solve
Poisson's equation and interpolate the field back to the particles:''','Limit the mesh lifecycle statement to the backends that implement it.')
edit('user-guide/field-solver/index.qmd','''| `NONE` | No solve | Available no-op | External fields only |''','''| `NONE` | No solve | Available no-op | External fields only |
| `KV` | Infinite coasting beam, no mesh | Restricted transverse RMS model | A single matched KV bunch in a static magnetic RING |''','List the implemented analytic backend.')
edit('user-guide/field-solver/index.qmd','''### `FFT` {#solver-fft}''','''### `KV` {#solver-kv}

```opal
FSKV: FIELDSOLVER, TYPE=KV, CURRENT=1000;
```

`CURRENT` is an explicit finite nonnegative coasting current magnitude in
amperes. It must equal the current used by `MATCH, SPACECHARGE=KV`; it is not
inferred from `BEAM.BCHARGE`, bunch length or the finite sample's total charge.
The transverse force coefficients are recomputed from the current beam moments.
There is no mesh deposition, Poisson solve or longitudinal self-force.
The reference velocity supplies the relativistic force reduction.

Tracking requires a matching KV result, `DISTRIBUTION, TYPE=KV, MOMENTS=...`,
one fresh beam/source and instantaneous injection. The [MATCH chapter](../matching.qmd)
gives the model and launch restrictions. For a positive current, an unresolved
transverse covariance is an error; a small population is not silently tracked
without force because it is below `MINBINEMITTED`.

Set only `TYPE` and `CURRENT`. Explicit mesh sizes, decomposition flags,
boundary conditions, binning, pipe/FFT2D5 controls, P3M settings and repeated-bunch
controls are rejected even when set to their usual defaults. Image-plane
corrections and P3M load weights are unsupported. The effective transverse
force does not provide physical self E/B fields for spin tracking; polarized
KV tracking is rejected. Establish time-step and statistical convergence.

### `FFT` {#solver-fft}''','Give the exact analytic solver configuration and its exclusions.')
edit('user-guide/field-solver/index.qmd','''[`NONE`, `FFT`, `P3M`, `OPEN`, `FFT2D5`]{#ug-18-08}''','''[`NONE`, `FFT`, `P3M`, `OPEN`, `FFT2D5`, `KV`]{#ug-18-08}''','Keep the parameter enumeration consistent with the implemented solver.')
edit('user-guide/field-solver/index.qmd','''| `FFT2D5MODEL` | `ORIGINAL` | `ORIGINAL` |''','''| `CURRENT` | required for `KV` | ≥ 0 [A] | Explicit coasting current magnitude; must match `MATCH.CURRENT`. Rejected for every other solver type. |
| `FFT2D5MODEL` | `ORIGINAL` | `ORIGINAL` |''','Document the new solver-specific attribute.')
edit('assets/scripts/sidebar-page-toc.html','''{ id: "multivariategauss", text: "MULTIVARIATEGAUSS" },''','''{ id: "multivariategauss", text: "MULTIVARIATEGAUSS" },
            { id: "kv", text: "KV" },''','Keep the custom distribution subsection menu complete.')
edit('assets/scripts/sidebar-page-toc.html','''{ id: "solver-none", text: "NONE" },''','''{ id: "solver-none", text: "NONE" },
            { id: "solver-kv", text: "KV" },''','Keep the custom backend menu complete.')
edit('troubleshooting/known-limitations.qmd','''- [COF-to-TRACK handover]''','''- [Transverse MATCH](../user-guide/matching.qmd) supports zero-current 4D optics
  and the restricted negligible-momentum-spread coasting KV model. It does not
  compute periodic dispersion or longitudinal/6D equilibrium. KV matching
  rejects overlapping element bodies or field regions. A periodic covariance
  does not certify collective stability or particle-tracking accuracy.
- [COF-to-TRACK handover]''','Make the matching scope visible without weakening the separate COF limitations.')
edit('reference/file-formats.qmd','''- [COF result JSON](#cof-result-json)''','''- [COF result JSON](#cof-result-json)
- [MATCH result JSON](#match-result-json)''','Include the new result schema in the format index.')
needle='| **Closed-orbit result:** exact `OUTPUT` filename |'
p=ROOT/'reference/file-formats.qmd';line=next(x for x in p.read_text().splitlines() if x.startswith(needle))
edit('reference/file-formats.qmd',line,line+'\n| **Matched covariance:** exact `OUTPUT` filename | Available for transverse MATCH | `MATCH, OUTPUT=...`<br>No file by default; one result after successful convergence. | Source orbit, covariance, emittances and numerical diagnostics; optional coasting KV map/current.<br>[MATCH JSON](#match-result-json). |','Add MATCH to the output inventory without replacing the COF schema.')
# Repair the earlier verbosity proposal against OrbitThreader::printCombinedLinearTransferMap.
for item in changes:
 if item['reason']=='Check the current map report verbosity rather than implying unconditional output.':
  item['replacement']=item['replacement'].replace('--info 4','--info 1')
  item['reason']='OrbitThreader prints the combined map at level1; COF/MATCH use level4.'
(HERE/'changes.json').write_text(json.dumps(changes,indent=2,ensure_ascii=False)+'\n')
print('Cross-reference and sampler/solver changes applied.')
