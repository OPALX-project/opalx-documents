import fs from 'node:fs';
import path from 'node:path';
import {spawn,execFileSync} from 'node:child_process';
import crypto from 'node:crypto';
import {analyze} from './analyze.mjs';
const root=path.dirname(new URL(import.meta.url).pathname),source='/Users/adelmann/git/rings/match-test/dba-kv',binary='/Users/adelmann/git/opalx-match/build_openmp/src/opalx';
const cases=[
 {tag:'zero-np1',current:0,ranks:1},{tag:'100-np1',current:100,ranks:1},
 {tag:'1000-np1',current:1000,ranks:1},{tag:'zero-np2',current:0,ranks:2},
 {tag:'100-np2',current:100,ranks:2},{tag:'1000-np2',current:1000,ranks:2},
 {tag:'1000-dt-half',current:1000,ranks:1,dt:6.25e-12},
 {tag:'ns2',current:1000,ranks:1,ns:2,host:true},
 {tag:'ns4',current:1000,ranks:1,ns:4,host:true},
 {tag:'ns8',current:1000,ranks:1,ns:8,host:true},
 {tag:'ns32',current:1000,ranks:1,ns:32,host:true}
];
const tags=new Set(process.argv.slice(2));
let queue=cases.filter(c=>!tags.size||tags.has(c.tag));
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const results=[];
async function run(c) {
 const directory=path.join(root,'runs',c.tag);fs.mkdirSync(directory,{recursive:true});
 for(const name of fs.readdirSync(source))fs.copyFileSync(path.join(source,name),path.join(directory,name));
 let setup=fs.readFileSync(path.join(directory,'setup.in'),'utf8');
 if(c.dt)setup=setup.replace('REAL TRACK_DT=1.25e-11;',`REAL TRACK_DT=${c.dt};`);
 fs.writeFileSync(path.join(directory,'setup.in'),setup);
 const base=c.host?'cof-match':(c.current===0?'zero-current':c.current===100?'100a':'1000a');
 let input=fs.readFileSync(path.join(directory,base+'.in'),'utf8').replace(/REAL CURRENT_A=\d+;/,`REAL CURRENT_A=${c.current};`).replace(/REAL NS_SC=\d+;/,`REAL NS_SC=${c.ns??16};`).replace(/REAL N_PARTICLES=\d+;/,'REAL N_PARTICLES=256;');
 fs.writeFileSync(path.join(directory,base+'.in'),input);
 const command=['-n',String(c.ranks),'--oversubscribe','--bind-to','none',binary,'--input',base+'.in','--info','2'];
 const record={...c,directory,command:['mpiexec',...command],binaryHash:sha(binary),inputs:Object.fromEntries(fs.readdirSync(directory).filter(n=>n.endsWith('.in')).map(n=>[n,sha(path.join(directory,n))])),started:new Date().toISOString()};
 fs.writeFileSync(path.join(directory,'run-metadata.json'),JSON.stringify(record,null,2)+'\n');
 const log=fs.openSync(path.join(directory,'run.log'),'w');
 console.log(JSON.stringify({event:'started',tag:c.tag}));
 const child=spawn('mpiexec',command,{cwd:directory,env:{...process.env,OMP_NUM_THREADS:'2',OMP_PROC_BIND:'false'},stdio:['ignore',log,log]});
 record.code=await new Promise((resolve,reject)=>{child.on('error',reject);child.on('close',resolve);});fs.closeSync(log);
 record.finished=new Date().toISOString();
 if(record.code===0){if(c.host){const m=JSON.parse(fs.readFileSync(path.join(directory,'matched.json'),'utf8'));record.match={phases:m.mode_fractional_phases,ns:m.coasting_kv.ns,residual:m.diagnostics.periodic_residual,iterations:m.coasting_kv.outer_iterations,covariance:m.covariance};}else record.analysis=analyze(directory,base);}
 results.push(record);fs.writeFileSync(path.join(root,'validation-'+(tags.size?[...tags].join('-'):'all')+'.json'),JSON.stringify(results,null,2)+'\n');
 console.log(JSON.stringify({event:'finished',tag:c.tag,code:record.code,n:record.analysis?.n,error:record.analysis?.finalError,actions:record.analysis?.finalActions,completed:record.analysis?.completed}));
 if(record.code!==0)throw new Error('OPALX failed: '+c.tag);
}
await Promise.all(Array.from({length:2},async()=>{while(queue.length)await run(queue.shift());}));
