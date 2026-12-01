// Reproduce the numerical tables and verify the exact uncommitted tested source.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const out=path.dirname(fileURLToPath(import.meta.url));
const repo='/Users/adelmann/git/opalx-match';
const read=name=>fs.readFileSync(path.join(out,name),'utf8');
const write=(name,data)=>fs.writeFileSync(path.join(out,name),data);
const assert=(test,message)=>{if(!test)throw Error(message);};
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const git=args=>execFileSync('git',args,{cwd:repo,encoding:'utf8'});
// CTest truncates successful JUnit stdout at 1024 bytes; LastTest.log is complete.
const focused=read('ctest-all-detail.log');
const previous='/Users/adelmann/git/opalx-documents/prs/693/match-694/dba-kv-tune-depression';
const referenceLines=fs.readFileSync(previous+'/reference-2p5mm.csv','utf8').trim().split('\n');
const keys=referenceLines[0].split(',');
const references=referenceLines.slice(1).map(line=>Object.fromEntries(line.split(',').map((v,i)=>[keys[i],+v])));
const reference=references.find(row=>row.current_A===1000);
const rows=new Map();
for(const m of focused.matchAll(/^(?:\d+: )?KV_OUTER NS=(\d+) iterations=(\d+) residual=(\S+) update=(\S+) covariance_error=(\S+) Qx=(\S+) Qy=(\S+)/gm)) {
 const row={ns:+m[1],iterations:+m[2],residual:+m[3],update:+m[4],covarianceError:+m[5],qx:+m[6],qy:+m[7]};
 if(rows.has(row.ns))assert(JSON.stringify(rows.get(row.ns))===JSON.stringify(row),'MPI log mismatch');
 rows.set(row.ns,row);
}
const data=[...rows.values()].sort((a,b)=>a.ns-b.ns);
assert(data.length===5,'Missing outer NS scan');
for(let i=0;i<data.length;++i) {
 data[i].tuneErrorX=Math.abs(data[i].qx-reference.Qx);
 data[i].tuneErrorY=Math.abs(data[i].qy-reference.Qy);
 if(i+1<data.length) {
  data[i].refinementRatio=data[i].covarianceError/data[i+1].covarianceError;
  data[i].observedOrder=Math.log2(data[i].refinementRatio);
 }
}
write('convergence.csv','NS,iterations,periodic_residual,update_residual,covariance_error,Qx,Qy,abs_dQx,abs_dQy,ratio,order\n'+data.map(r=>[r.ns,r.iterations,r.residual,r.update,r.covarianceError,r.qx,r.qy,r.tuneErrorX,r.tuneErrorY,r.refinementRatio??'',r.observedOrder??''].join(',')).join('\n')+'\n');
const lower=[...focused.matchAll(/^(?:\d+: )?KV_OUTER_LOWER I=100 NS=16 iterations=(\d+) residual=(\S+) Qx=(\S+) Qy=(\S+)/gm)].map(m=>({current_A:100,ns:16,iterations:+m[1],residual:+m[2],qx:+m[3],qy:+m[4]}));
assert(lower.length>0 && lower.every(row=>JSON.stringify(row)===JSON.stringify(lower[0])),'Missing/different lower-current output');
const before=JSON.parse(read('tested-source-sha256.json'));
const after=Object.fromEntries(Object.keys(before).map(p=>[p,hash(path.join(repo,p))]));
assert(JSON.stringify(before)===JSON.stringify(after),'Source changed after tests');
const xml=read('ctest-all.xml');
const count=attribute=>+xml.match(new RegExp('\\b'+attribute+'="(\\d+)"'))[1];
const inventory=JSON.parse(read('test-inventory.json'));
const ranks=t=>{const i=t.command.indexOf('-n');return i<0?1:+t.command[i+1];};
assert(count('tests')===inventory.tests.length && count('failures')===0 && count('skipped')===0,'Incomplete/failed full CTest suite');
const skipped=[...new Set([...focused.matchAll(/\[\s*SKIPPED\s*\]\s+([A-Za-z_][\w]*\.[A-Za-z_][\w]*)/g)].map(m=>m[1]))];
const baseline='cf5344e8b3d35edc4a90a04293c13d9cedf5c231';
const publicationFile=path.join(out,'publication.json');
const publication=fs.existsSync(publicationFile)?JSON.parse(fs.readFileSync(publicationFile,'utf8')):null;
const currentHead=git(['rev-parse','HEAD']).trim();
assert(currentHead===baseline||currentHead===publication?.commit,'HEAD changed');
let patch=git(['diff',baseline,'--',...Object.keys(before)]);
for(const file of ['src/Algorithms/TransverseKvMatcher.cpp','src/Algorithms/TransverseKvMatcher.h']) {
 if(git(['ls-files','--',file]).trim())continue;
 try {patch+=git(['diff','--no-index','--','/dev/null',file]);}
 catch(error){assert(error.status===1,'Cannot collect new-file diff');patch+=error.stdout;}
}
write('review.patch',patch);
const older=JSON.parse(fs.readFileSync(path.join(out,'../dba-kv-tps-comparison/result.json'),'utf8'));
for(const [file,expected]of Object.entries(older.inputSha256))assert(hash(file)===expected,'Original DBA input changed');
const result={head:currentHead,testedBaseline:baseline,branch:git(['branch','--show-current']).trim(),
 status:publication?'committed_pushed_issue_updated':'validated_uncommitted',
 ctest:{targets:count('tests'),failures:count('failures'),skippedTargets:count('skipped'),
 multiRankTargets:inventory.tests.filter(t=>ranks(t)>1).map(t=>({name:t.name,ranks:ranks(t)})),
 conditionalGTestSkips:skipped,elapsedSeconds:+read('ctest-all.log').match(/Total Test time \(real\) =\s*([\d.]+)/)[1]},
 compilerWarnings:(read('build-all.log').match(/warning:/g)??[]).length,
 doxygenWarnings:fs.readFileSync(repo+'/build_openmp/tps-doxygen-warnings.log','utf8').trim(),
 sourceHashesMatch:true,sourceSha256:after,originalDbaInputsUnchanged:true,
 reference:{file:previous+'/reference-2p5mm.csv',sha256:hash(previous+'/reference-2p5mm.csv'),current_A:1000,qx:reference.Qx,qy:reference.Qy},
 nsScan:data,lowerCurrent:lower[0],
 scope:'Uncoupled 4D coasting KV, fixed current and normalized x/y emittances; explicitly identified DBA symmetry cell; collective stability and 6D bunch matching not certified',
 commands:{build:'cmake --build build_openmp -j 6',tests:'OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8',docs:'cmake --build build_openmp --target tps_docs'},
 overlaps:'deferred; existing isolation guard unchanged'};
write('result.json',JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({targets:result.ctest.targets,multiRankTargets:result.ctest.multiRankTargets.length,
 failures:result.ctest.failures,conditionalGTestSkips:skipped.length,sourceUnchanged:true,
 compilerWarnings:result.compilerWarnings,doxygenWarnings:result.doxygenWarnings,nsScan:data},null,2));
