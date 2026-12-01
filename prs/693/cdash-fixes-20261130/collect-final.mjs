import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process';
const root=path.dirname(new URL(import.meta.url).pathname);
const source='/Users/adelmann/git/opalx-match';
const read=name=>fs.readFileSync(path.join(root,name),'utf8');
const attr=(s,name)=>s.match(new RegExp('(?:^|\\s)'+name+'="([^"]*)"'))?.[1];
function suite(prefix,expected) {
 const text=read(prefix+'.log'),xml=read(prefix+'.xml');
 if(!text.includes('100% tests passed, 0 tests failed out of '+expected))throw Error('Incomplete or failing '+prefix);
 const tests=[...xml.matchAll(/<testcase\b([^>]*?)(?:\/>|>([\s\S]*?)<\/testcase>)/g)].map(m=>({name:attr(m[1],'name'),seconds:Number(attr(m[1],'time')),failed:/<failure\b/.test(m[2]||''),skipped:/<skipped\b/.test(m[2]||'')}));
 if(tests.length!==expected||tests.some(t=>t.failed||t.skipped))throw Error('Unexpected JUnit records '+prefix);
 return {targets:expected,failures:0,skippedTargets:0,seconds:Number(text.match(/Total Test time \(real\) =\s+([\d.]+)/)[1]),tests};
}
const inventory=JSON.parse(read('inventory-audit.json'));
const release=suite('release-final-tests',199),debug=suite('debug-final-tests',199),isolated=suite('debug-isolated-tests',2);
const skips=name=>[...new Set([...read(name).matchAll(/\[\s*SKIPPED\s*\]\s+(\S+\.\S+)/g)].map(m=>m[1]))];
release.conditionalSkippedCases=skips('release-final-detail.log');
debug.conditionalSkippedCases=skips('debug-final-detail.log');
release.mpiTargets=debug.mpiTargets=inventory.mpiTargets;
const db=JSON.parse(read('debug-inventory-after.json'));
const rb=JSON.parse(read('release-inventory-after.json'));
if(db.tests.length!==rb.tests.length)throw Error('Different Debug inventory');
for(const t of db.tests){
 const other=rb.tests.find(r=>r.name===t.name);
 const normalized=t.command.map(s=>s.replace(source+'/build/',source+'/build_openmp/'));
 if(JSON.stringify(normalized)!==JSON.stringify(other.command))throw Error('Different Debug launch '+t.name);
}
for(const file of ['release-build.log','release-final-build.log','debug-build.log','debug-final-build.log'])
 if(/\bwarning:|\berror:/i.test(read(file)))throw Error('Compiler diagnostics in '+file);
if(fs.statSync(path.join(source,'build_openmp/tps-doxygen-warnings.log')).size)throw Error('Doxygen warnings');
execFileSync('git',['diff','--check'],{cwd:source});
const changed=execFileSync('git',['diff','--name-only'],{cwd:source,encoding:'utf8'}).trim().split('\n');
execFileSync('/opt/homebrew/opt/llvm@21/bin/clang-format',['--dry-run','--Werror',...changed.filter(p=>/\.(cpp|h)$/.test(p))],{cwd:source});
const hashes=Object.fromEntries(changed.map(file=>[file,crypto.createHash('sha256').update(fs.readFileSync(path.join(source,file))).digest('hex')]));
fs.writeFileSync(path.join(root,'tested-source-hashes.json'),JSON.stringify(hashes,null,2)+'\n');
fs.writeFileSync(path.join(root,'review.patch'),execFileSync('git',['diff','--no-ext-diff'],{cwd:source}));
const before=95.95,after=isolated.tests.find(t=>t.name==='TestDbaKvSpaceCharge').seconds;
const result={status:'validated_uncommitted',base:execFileSync('git',['rev-parse','HEAD'],{cwd:source,encoding:'utf8'}).trim(),branch:execFileSync('git',['branch','--show-current'],{cwd:source,encoding:'utf8'}).trim(),release,debug,isolated,shuffle:suite('shuffle-tests',2),inventoryAudit:inventory,benchmark:{dbaBeforeSeconds:before,dbaAfterSeconds:after,reductionPercent:100*(before-after)/before,speedup:before/after},sourceHashes:hashes,checks:{compilerWarnings:0,doxygenWarnings:0,format:'pass',diff:'pass',unchangedNumericalTolerances:true,unchangedTimeouts:true,unchangedLaunchPatterns:true},remaining:['CUDA/HIP frontend and GPU execution require CI confirmation.','Upstream IPPL CMP0155 deprecation is separate dependency housekeeping; no fetched code changed.','Slurm allocation contention was separate; launch policy unchanged.']};
fs.writeFileSync(path.join(root,'results.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({release:release.seconds,debug:debug.seconds,targets:release.targets,mpi:inventory.mpiTargets,isolated:isolated.tests,benchmark:result.benchmark,conditionalSkips:{release:release.conditionalSkippedCases,debug:debug.conditionalSkippedCases},files:changed.length}));
