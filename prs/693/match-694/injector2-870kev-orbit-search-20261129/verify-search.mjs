import fs from 'node:fs';import assert from 'node:assert/strict';
const r=JSON.parse(fs.readFileSync('search-summary.json'));const checks=[];
const check=(name,value)=>{assert(value,name);checks.push(name);};
check('Ten distinct native solutions: eight planar and a nonplanar reflection pair',r.branches.length===10&&r.branches.filter(b=>Math.abs(b.y_m)<1e-6).length===8);
check('No native MATCH accepted',!r.found_match&&r.branches.every(b=>b.match==='rejected'&&b.stability==='UNSTABLE'));
const expected={diagnostic:552,dense:48461,'dense-refined':48461,'offplane-local':1189,cartesian:388,'cartesian-near':1390};for(const [name,n] of Object.entries(expected))check(`${name} search completed ${n} attempts`,r.diagnostic_searches.find(s=>s.prefix===name)?.attempts===n);
let maxClosure=0,maxRankGrowthChange=0;
for(const branch of r.branches){check(`${branch.label}: all three verification profiles completed`,branch.verification.length===3&&['mpi2','dt-half','fd-half'].every(p=>branch.verification.some(v=>v.profile===p)));
 for(const v of branch.verification){const p=v.directory,a=JSON.parse(fs.readFileSync(`${p}/cof.json`)).orbits[0],settings=a.solver.settings;assert.equal(settings.position_tolerance_m,1e-10);assert.equal(settings.momentum_tolerance_mc,1e-10);assert.equal(settings.max_iterations,30);assert.equal(settings.max_steps,50000);assert.equal(settings.max_path_m,8);
  assert.equal(a.optics.stability,'UNSTABLE');assert(v.cof==='converged'&&v.match==='rejected');assert(fs.readFileSync(`${p}/run.log`,'utf8').includes('MATCH requires two stable, well-conditioned oscillatory modes.'));assert(!fs.existsSync(`${p}/matched.json`));
  const closure=Math.max(...a.solution.closure_residual.map(Math.abs));assert(closure<=1e-10);maxClosure=Math.max(maxClosure,closure);
  if(Math.abs(branch.y_m)>1e-3){assert(Math.abs(a.solution.section_coordinates[2]-branch.y_m)<1e-7);assert(Math.abs(settings.initial_coordinates[2]-branch.y_m)<1e-12);}
  if(v.profile==='mpi2')maxRankGrowthChange=Math.max(maxRankGrowthChange,Math.abs(v.largest_multiplier_modulus/branch.largest_multiplier_modulus-1));
 }
}
const minus=r.branches.find(b=>b.label==='IM'),plus=r.branches.find(b=>b.label==='IP');check('Nonplanar pair obeys vertical reflection at the section',Math.abs(minus.radius_mm-plus.radius_mm)<1e-7&&Math.abs(minus.radial_momentum_mc-plus.radial_momentum_mc)<1e-12&&Math.abs(minus.y_m+plus.y_m)<1e-12&&Math.abs(minus.py_mc+plus.py_mc)<1e-12);
fs.writeFileSync('verification.json',JSON.stringify({passed:true,checks,native_refinement_checks:30,maxClosure,maxRelativeRankGrowthDifference:maxRankGrowthChange,acceptance_tolerances_changed:false},null,2)+'\n');console.log(`${checks.length} diagnostic checks passed; 30 native MPI/refinement runs; largest closure ${maxClosure}.`);
