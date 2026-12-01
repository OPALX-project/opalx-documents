import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';
const src='/Users/adelmann/git/rings/match-test/injector2-870kev';
const root=process.cwd(),phase=process.argv[2]||'focused';
const settings={dt:5e-11,fd:[1e-6,1e-7,1e-6,1e-7],xtol:1e-10,ptol:1e-10,maxit:30,maxsteps:50000,maxpath:8};
const seeds=[];
const add=(r,pr,y=0,py=0)=>{if(!seeds.some(s=>s.r===r&&s.pr===pr&&s.y===y&&s.py===py))seeds.push({r,pr,y,py});};
if(phase==='focused'){add(.392,-.00550008);for(const r of [.372,.382,.392,.402,.412])for(const p of [-.0115,-.0085,-.00550008,-.0025,.0005])add(r,p);}
else if(phase==='wide'){for(let i=0;i<=12;i++)for(let j=0;j<=12;j++)add(.252+.025*i,-.03+.005*j);}
else if(phase==='nearby'){for(let i=0;i<=12;i++)for(let j=0;j<=12;j++)add(.352+.006666666666666667*i,-.0175+.0025*j);}
else if(phase==='outer'){for(let i=0;i<=12;i++)for(let j=0;j<=10;j++)add(.58+.06*i,-.035+.007*j);}
else if(phase.startsWith('candidates')){for(const line of fs.readFileSync(process.argv[3]||'candidate-seeds.txt','utf8').trim().split('\n')){const [r,p,y,py]=line.trim().split(/\s+/).map(Number);add(r,p,y,py);}}
else if(phase==='offplane'){for(const y of [-.02,-.01,.01,.02])for(const py of [-.003,0,.003])for(const r of [.352,.392,.432])add(r,-.00550008,y,py);}
else throw Error('Unknown phase');
fs.writeFileSync(`${phase}-seeds.json`,JSON.stringify({phase,settings,seeds},null,2)+'\n');
let next=0,done=0,records=[];const start=Date.now();
async function worker(){while(next<seeds.length){const index=next++,seed=seeds[index],id=`${phase}-${String(index).padStart(3,'0')}`,dir=path.join(root,'runs',id);if(fs.existsSync(dir))throw Error(`Refuse to reuse run directory: ${dir}`);fs.mkdirSync(dir,{recursive:true});
 let orbit=fs.readFileSync(`${src}/orbit.in`,'utf8').replace('../fieldmap/injector2-ZYKL9Z.NAR','/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR').replace(/X=-0\.08538602897941228, PX=-0\.0022481098356587383, Y=0, PY=0,/,`X=${(seed.r-.392).toPrecision(17)}, PX=${seed.pr.toPrecision(17)}, Y=${seed.y.toPrecision(17)}, PY=${seed.py.toPrecision(17)},`).replace('// This branch is unstable at 870 keV; MATCH must reject it.','// Multistart search: stability must be assessed after convergence.');
 fs.writeFileSync(path.join(dir,'orbit.in'),orbit);fs.writeFileSync(path.join(dir,'lattice.in'),fs.readFileSync(`${src}/lattice.in`,'utf8').replace('../fieldmap/injector2-ZYKL9Z.NAR','/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR'));
 fs.writeFileSync(path.join(dir,'search.in'),'CALL, FILE="orbit.in";\nMATCHED: MATCH, ORBIT=ORBIT, MODEEMITTANCES_N={2e-6,7e-6}, OUTPUT="matched.json";\nQUIT;\n');
 const fd=fs.openSync(path.join(dir,'run.log'),'w'),t0=Date.now();
 const result=await new Promise(resolve=>{const child=spawn('/opt/homebrew/bin/mpiexec',['-n','1','--oversubscribe','--bind-to','none','/Users/adelmann/git/opalx-match/build_openmp/src/opalx','--input','search.in','--info','4'],{cwd:dir,env:{...process.env,OMP_NUM_THREADS:'1',OMP_PROC_BIND:'false'},stdio:['ignore',fd,fd]});child.on('error',e=>resolve({exitCode:null,error:e.message}));child.on('exit',(code,signal)=>resolve({exitCode:code,signal}));});fs.closeSync(fd);
 const record={id,seed,...result,wallTime_s:(Date.now()-t0)/1000};
 if(fs.existsSync(path.join(dir,'cof.json'))){const a=JSON.parse(fs.readFileSync(path.join(dir,'cof.json'))).orbits[0];record.cof='converged';record.solution={r:.392+a.solution.section_coordinates[0],pr:a.solution.section_coordinates[1],y:a.solution.section_coordinates[2],py:a.solution.section_coordinates[3]};record.stability=a.optics.stability;record.eigenvalues=a.optics.eigenvalues;record.maxModulus=Math.max(...a.optics.eigenvalues.map(e=>Math.hypot(e.real,e.imag)));record.closure=a.solution.closure_residual;record.iterations=a.solver;record.match=fs.existsSync(path.join(dir,'matched.json'))?'passed':'rejected';if(record.match==='passed')record.matchDiagnostics=JSON.parse(fs.readFileSync(path.join(dir,'matched.json'))).diagnostics;
 }else{record.cof='failed';let log=fs.readFileSync(path.join(dir,'run.log'),'utf8').replaceAll('\0','');record.error=log.split('\n').filter(l=>/Status=|failed|Error>|diagnostic|Exception|error|No admissible|Newton/.test(l)).slice(-10).join('\n');}
 records.push(record);fs.appendFileSync(`${phase}-records.ndjson`,JSON.stringify(record)+'\n');done++;if(record.match==='passed'||done%5===0||index===0){console.log(JSON.stringify({done,total:seeds.length,id,cof:record.cof,solution:record.solution,stability:record.stability,match:record.match,elapsed_s:(Date.now()-start)/1000}));}
 }}
await Promise.all([worker(),worker()]);records.sort((a,b)=>a.id.localeCompare(b.id));fs.writeFileSync(`${phase}-results.json`,JSON.stringify({phase,settings,wallTime_s:(Date.now()-start)/1000,records},null,2)+'\n');console.log(`Completed ${phase}: ${records.length} trials, ${records.filter(r=>r.cof==='converged').length} converged, ${records.filter(r=>r.match==='passed').length} MATCH accepted`);
