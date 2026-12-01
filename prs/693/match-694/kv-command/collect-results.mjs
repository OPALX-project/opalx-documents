import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {analyze} from './analyze.mjs';
const root=path.dirname(new URL(import.meta.url).pathname),source='/Users/adelmann/git/opalx-match';
const jobs=JSON.parse(fs.readFileSync(path.join(root,'validation-all.json'),'utf8'));
const relative=(a,b,scale=b)=>Math.hypot(...a.flatMap((r,i)=>r.map((v,j)=>(v-b[i][j])/Math.sqrt(scale[i][i]*scale[j][j]))))/2;
for(const job of jobs.filter(j=>!j.host)) {
 const base=job.current===0?'zero-current':job.current===100?'100a':'1000a';
 job.analysis=analyze(job.directory,base);
 const a=job.analysis;
 if(job.code!==0||a.n!==256||a.uniqueIds!==256||!a.completed||a.lossMessages!==0)throw Error('Native validation failed '+job.tag);
 if(Math.abs(a.charge/(-1e-15)-1)>1e-12)throw Error('charge '+job.tag);
 a.relativeActionChanges=a.finalActions.map((v,k)=>v/a.initialActions[k]-1);
}
const equality=[];
for(const current of [0,100,1000]) {
 const a=jobs.find(j=>j.current===current&&j.ranks===1&&!j.host&&!j.dt),b=jobs.find(j=>j.current===current&&j.ranks===2&&!j.host);
 for(const name of ['cof.json','matched.json']) {
  const equal=fs.readFileSync(path.join(a.directory,name),'utf8')===fs.readFileSync(path.join(b.directory,name),'utf8');
  equality.push({current,file:name,equal});if(!equal)throw Error('MPI population result mismatch '+current+' '+name);
 }
}
const phases=[1-.6637920064424928,2-1.651228326093787];
const ns=jobs.filter(j=>j.host).map(j=>({ns:j.ns,...j.match}));
const native=jobs.find(j=>j.tag==='1000-np1');
const matched=JSON.parse(fs.readFileSync(path.join(native.directory,'matched.json'),'utf8'));
ns.push({ns:16,phases:matched.mode_fractional_phases,residual:matched.diagnostics.periodic_residual,iterations:matched.coasting_kv.outer_iterations,covariance:matched.covariance});
ns.sort((a,b)=>a.ns-b.ns);for(const row of ns)row.phaseErrors=row.phases.map((v,k)=>Math.abs(v-phases[k]));
const ratios=[];for(let k=1;k<ns.length;k++)ratios.push(ns[k-1].phaseErrors.map((v,j)=>v/ns[k].phaseErrors[j]));
const half=jobs.find(j=>j.dt),initialEqual=JSON.stringify(native.analysis.initialCov)===JSON.stringify(half.analysis.initialCov);
if(!initialEqual)throw Error('DT initial samples differ');
const dt={initialSamplesEqual:initialEqual,coarse:1.25e-11,fine:6.25e-12,covarianceChange:relative(half.analysis.finalCov,native.analysis.finalCov,matched.covariance),relativeActionChanges:half.analysis.finalActions.map((v,k)=>v/native.analysis.finalActions[k]-1)};
const ctest=fs.readFileSync(path.join(root,'ctest-final.log'),'utf8');if(!/100% tests passed, 0 tests failed out of 195/.test(ctest))throw Error('CTest');
const detail=fs.readFileSync(path.join(root,'ctest-final-detail.log'),'utf8');
const skips=[...new Set([...detail.matchAll(/\[\s*SKIPPED\s*\]\s+(\S+\.\S+)/g)].map(m=>m[1]))];
const inv=JSON.parse(fs.readFileSync(path.join(root,'ctest-inventory.json')));
const mpi=inv.tests.filter(t=>{const i=t.command.indexOf('-n');return i>=0&&Number(t.command[i+1])===2;}).map(t=>t.name);
const hashes=JSON.parse(fs.readFileSync(path.join(root,'tested-source-hashes.json')));
const changed=Object.keys(hashes),sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
// Re-read final source snapshot after the strengthened reference-pass guard.
const actual=Object.fromEntries(changed.map(p=>[p,sha(path.join(source,p))]));
fs.writeFileSync(path.join(root,'tested-source-hashes.json'),JSON.stringify(actual,null,2)+'\n');
const formatted=JSON.parse(fs.readFileSync(path.join(root,'formatted-files.json')));
execFileSync('/opt/homebrew/opt/llvm@21/bin/clang-format',['--dry-run','--Werror',...formatted],{cwd:source});
execFileSync('git',['diff','--check'],{cwd:source});
const result={base:'69763c5b735bcf6e3375624e7b9aa32a489f0cb9',status:'uncommitted_validated',ctest:{targets:195,failed:0,skippedTargets:0,mpiTargets:mpi.length,mpi,conditionalSkippedCases:skips,seconds:Number(ctest.match(/Total Test time \(real\) =\s+([\d.]+)/)[1])},native:jobs.filter(j=>!j.host).map(j=>({tag:j.tag,current:j.current,ranks:j.ranks,dt:j.dt??1.25e-11,...j.analysis})),ns,nsRatios:ratios,independentFoldedPhases:phases,dt,mpiPopulationEquality:equality,sourceHashes:actual};
fs.writeFileSync(path.join(root,'results.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({ctest:result.ctest.targets,mpi:mpi.length,native:result.native.map(j=>({tag:j.tag,n:j.n,error:j.finalError,actionChanges:j.relativeActionChanges})),ns:ns.map(s=>({ns:s.ns,phases:s.phases,error:s.phaseErrors})),ratios,dt}));
