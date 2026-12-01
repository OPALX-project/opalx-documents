"""Apply source-checked, scoped manual changes without replacing unrelated drafts."""
from pathlib import Path
import json
ROOT=Path('/Users/adelmann/git/opalx-manual');HERE=Path(__file__).resolve().parent
changes=[]
def edit(path,old,new,reason):
 p=ROOT/path;s=p.read_text();assert s.count(old)==1,(path,old[:100],s.count(old))
 p.write_text(s.replace(old,new));changes.append({'id':f'CM-{len(changes)+1:02d}','path':path,'original':old,'replacement':new,'reason':reason,'status':'applied','authorization':'User requested revision/addition and local render; no publication authorized'})
edit('_quarto.yml','        - user-guide/tracking.qmd\n','        - user-guide/tracking.qmd\n        - user-guide/matching.qmd\n','Add the new matching chapter immediately after Tracking.')
p=ROOT/'user-guide/tracking.qmd';s=p.read_text();start=s.index('The initial `MATCH` implementation');end=s.index('\n:::',start)
edit('user-guide/tracking.qmd',s[start:end],'''`MATCH` computes a periodic transverse covariance from a successful named COF.
It supports zero current and the restricted coasting KV model at prescribed
current. The [Transverse Matching chapter](matching.qmd) gives all attributes,
coordinate conventions, distribution initialization and tracking restrictions.

COF finds the external closed orbit; MATCH determines second moments; ordinary
TRACK/RUN advances the sampled particles. These are separate calculations.
`OPTION, ENABLELINEARTRANSFERMAPS` is not required to run COF or MATCH.''','Replace the incomplete zero-current-only draft with a stable link to the full dedicated chapter.')
edit('user-guide/tracking.qmd','### Tracking controls on COF','### Tracking controls on COF {#cof-tracking-controls}','Stable link to the complete COF ray-control table.')
edit('user-guide/tracking.qmd','### Solver controls on COF','### Solver controls on COF {#cof-solver-controls}','Stable link to the complete COF solver-control table.')
edit('user-guide/tracking.qmd','empty `OUTPUT` filename is invalid.','''empty `OUTPUT` filename is invalid. Main input files and all successfully opened
`CALL` files are protected, including relative, symbolic-link and hard-link
aliases. Replacement preserves an existing result's group and ordinary
permission bits; new files use the process umask. COF and MATCH use the same
[output-publication rules](../reference/file-formats.qmd#cof-result-json).

COF's `DT`, `TIMEINTEGRATOR`, `FDSTEP` and solver settings are local to that
command. Global `LINEARTRANSFERMAP*` options select OrbitThreader maps, not COF.
A converged orbit need not have stable transverse modes: MATCH requires the
additional stable-mode and covariance checks.''','Document shared safe output and independence from global map options.')
edit('user-guide/tracking.qmd', '''TRACK checks the lattice name, particle species, mass, charge and reference
momentum against the stored result. Keep the lattice and field definitions
unchanged between solve and handover; recompute COF after changing them. The
name check does not detect changes to fields or geometry under the same name.''','''TRACK checks the live lattice configuration as well as the lattice name,
particle species, mass, charge and reference momentum. Changes to fields,
geometry, placement, apertures or member order require a fresh COF, and a fresh
MATCH when its covariance is used. Repeating an identical RING declaration is
accepted; preparation-assigned membership tags do not constitute a lattice edit.
The outer sequence must remain a RING. Stored results are snapshots, not live
views of later lattice edits.''','Replace the obsolete same-name-edit warning with the tested comparison and redeclaration policy.')
edit('user-guide/tracking.qmd','integration. Both values use the same particle deposition,','integration. Both values use the same particle deposition,','') if False else None
edit('user-guide/tracking.qmd','Both values use the same particle deposition,\nPoisson solver, Green function, Boris momentum update, and position drifts.','''For PIC solvers both values use the same particle deposition, Poisson solver,
Green function, Boris momentum update and position drifts. With
[`TYPE=KV`](field-solver/index.qmd#solver-kv), the update evaluates the analytic
RMS force instead of depositing charge and solving Poisson's equation.''','The new analytic solver is not a mesh Poisson solve.')
edit('user-guide/options.qmd','## Numerical linear transfer maps','## Numerical linear transfer maps {#numerical-linear-transfer-maps}','Stable cross-reference for three independent sets of map controls.')
edit('user-guide/options.qmd','## Numerical linear transfer maps {#numerical-linear-transfer-maps}\n','''## Numerical linear transfer maps {#numerical-linear-transfer-maps}

These global options calculate external-field maps along the OrbitThreader
reference. They do not enable particle tracking through a polynomial map and
are not required by COF or MATCH. The three interfaces have independent controls:

::: {.table-responsive tabindex="0" role="region" aria-label="Map and matching control scopes"}
| Calculation | Integration/time step | Finite-difference controls | Space charge |
|---|---|---|---|
| OrbitThreader maps | `OPTION.LINEARTRANSFERMAPINTEGRATOR`, `TRACK.DT` | `OPTION.LINEARTRANSFERMAPSTEPS`, `OPTION.LINEARTRANSFERMAPRICHARDSON` | Excluded. |
| COF return map | `COF.TIMEINTEGRATOR`, `COF.DT` | Four `COF.FDSTEP` values in `(x,px,y,py)` | Excluded. |
| Zero-current MATCH | Uses the completed COF matrix | No additional map rays | Excluded. |
| KV MATCH | COF ray integrator and `COF.DT` | Six `MATCH.FDSTEP` values and `MATCH.RICHARDSON`; `MATCH.NS` controls splitting | Self-consistent coasting KV. |
:::

See the complete [COF attributes](tracking.qmd#cof-tracking-controls) and
[MATCH attributes](matching.qmd#match-attributes). Production particle tracking
still uses its own time steps and Boris integration.
''','Make scope, coordinates and independent controls explicit rather than conflating the three calculators.')
edit('user-guide/options.qmd','No effect on particle TRACK, disabled-map or secondary-species threading.','No effect on particle TRACK, COF/MATCH, disabled-map or secondary-species threading.','The global map integrator is not the COF/MATCH integrator.')
edit('user-guide/options.qmd','| `MINBINEMITTED` | `10` | Delay space-charge calculation until the primary container has more particles than this threshold. |','| `MINBINEMITTED` | `10` | PIC emission gate: delay solving until the global particle count is above this threshold. Instantaneously injected KV tracking bypasses this gate; a positive-current run still requires a resolvable transverse covariance. |','The KV solver now bypasses the PIC emission threshold by design.')
edit('user-guide/options.qmd','the most recent completed checkpoint. See [Checkpoint and restart](../reference/file-formats.qmd#checkpoint-restart).','''the most recent completed checkpoint. See [Checkpoint and restart](../reference/file-formats.qmd#checkpoint-restart).
For eligible analytic-ring tracking, a positive checkpoint frequency also selects
fixed nominal particle steps instead of the default boundary retries; this is a
tracking-policy change even if no checkpoint becomes due during the run. See
[boundary refinement](tracking.qmd#ring-boundary-refinement). Do not use it as a
substitute for a time-step accuracy study.''','State the existing tracking-policy side effect relevant to matched KV validation.')
edit('physics/linear-transfer-maps.qmd','The combined matrix and diagnostics are printed to stdout.','The combined matrix and diagnostics are printed at `--info 4` or higher.','Check the current map report verbosity rather than implying unconditional output.')
edit('physics/linear-transfer-maps.qmd','''change the ray integrator, Richardson refinement, field-support selection or
section-crossing rules. First-order TPS storage does not enable higher-order
particle-map tracking or split-operator space-charge tracking.''','''change the ray integrator, Richardson refinement, field-support selection or
section-crossing rules. Ordinary TRACK/RUN still integrates particles through
fields rather than applying these stored polynomials. Nonlinear map construction,
normal-form analysis and GPU batch map evaluation are not input-command features.
The separate [coasting-KV MATCH calculation](#periodic-transverse-covariance)
composes linear external transports and self-field kicks; it does not turn the
OrbitThreader diagnostic maps into a polynomial particle tracker.''','Distinguish first-order TPS storage, covariance transport, actual KV particle forces and deferred nonlinear map tracking.')
edit('physics/linear-transfer-maps.qmd','''For the fixed-energy COF return map, the four-dimensional TPS chart instead uses
$(x,p_x,y,p_y)$ with mechanical momenta in $p/(mc)$. Its physical Jacobian is
passed to the existing LAPACK eigenanalysis. The Newton QR solve, stability
criteria and full-tune trajectory analysis retain their existing definitions.''','''For the fixed-energy COF return map, the four-dimensional TPS chart instead uses
$(x,p_x,y,p_y)$ with mechanical momenta in $p/(mc)$. Its physical Jacobian is
passed to LAPACK eigenanalysis. The separate four-coordinate Newton QR solve
and full-tune trajectory analysis retain their own definitions. The six-coordinate
input-difference solve uses TPS LU factorization; it is not the COF Newton system.
Maps retain their entrance/exit charts and reference frames, so incompatible
composition is rejected. The complete pass is a value-owned snapshot; replacing
live element attachments does not update previously retained optics.''','Describe the current TPS algebra and snapshot contracts, without changing the existing QR or LAPACK solver claims.')
edit('physics/linear-transfer-maps.qmd','''This rigid change preserves distances, momentum norms and the distribution's
local correlations. It does not modify the integration algorithm or establish
space-charge equilibrium.''','''This rigid change preserves distances, momentum norms and the distribution's
local correlations. It does not modify the integration algorithm or establish
space-charge equilibrium. MATCH separately prepares the covariance and sampling
projection described in the [matching model](#periodic-transverse-covariance).''','Explain how MATCH initialization relates to ordinary orbit-local placement.')
edit('reference/commands.qmd','| [`MATCH`](../user-guide/tracking.qmd#opalx-match-command) | MATCH feature branch: compute a named zero-current transverse 4D covariance from COF; use DISTRIBUTION MOMENTS to sample it. |','| [`MATCH`](../user-guide/matching.qmd) | Compute a named zero-current or coasting-KV transverse covariance from COF; initialize a distribution with `MOMENTS`. |','Point to the new complete user chapter and both implemented matching models.')
# No changes to unrelated draft paragraphs or retained legacy OPAL blocks.
(HERE/'changes.json').write_text(json.dumps(changes,indent=2,ensure_ascii=False)+'\n')
print(f'Applied {len(changes)} scoped replacements.')
