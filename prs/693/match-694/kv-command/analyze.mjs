import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
const root=path.dirname(new URL(import.meta.url).pathname);
export function dataset(file,name,integer=false) {
 const temporary=path.join(root,'dataset-'+process.pid+'.bin');
 try {
  execFileSync('/opt/homebrew/bin/h5dump',['-d','/Step#0/'+name,'-b','LE','-o',temporary,file],{stdio:'pipe'});
  const bytes=fs.readFileSync(temporary);const values=new Float64Array(bytes.length/8);
  for(let i=0;i<values.length;i++)values[i]=integer?Number(bytes.readBigInt64LE(8*i)):bytes.readDoubleLE(8*i);
  return values;
 } finally {if(fs.existsSync(temporary))fs.unlinkSync(temporary);}
}
export function covariance(q) {
 const n=q[0].length,mean=q.map(a=>a.reduce((s,v)=>s+v,0)/n);
 const cov=q.map(()=>Array(q.length).fill(0));
 for(let i=0;i<n;i++)for(let a=0;a<q.length;a++)for(let b=0;b<=a;b++)cov[a][b]+=(q[a][i]-mean[a])*(q[b][i]-mean[b])/n;
 for(let a=0;a<q.length;a++)for(let b=0;b<a;b++)cov[b][a]=cov[a][b];
 return {n,mean,cov};
}
function distance(a,b) {return Math.hypot(...a.flatMap((row,i)=>row.map((v,j)=>(v-b[i][j])/Math.sqrt(b[i][i]*b[j][j]))))/2;}
export function analyze(directory,base,logName='run.log') {
 const matched=JSON.parse(fs.readFileSync(path.join(directory,'matched.json'),'utf8'));
 const log=fs.readFileSync(path.join(directory,logName),'utf8');
 const initial=log.match(/\* Cov Matrix :\s*\n((?:[^\n]*\* (?:[-+\d.eE]+\s+){5}[-+\d.eE]+\s*\n){6})/);
 const initialCov=initial?initial[1].trim().split('\n').map(s=>s.split('* ')[1].trim().split(/\s+/).map(Number)).slice(0,4).map(r=>r.slice(0,4)):null;
 const file=path.join(directory,base+'.h5');
 const names=['x','px','y','py','z','pz'],q=names.map(name=>dataset(file,name));
 const common=covariance(q);
 // This planar DBA launches/returns in a field-free reference-aligned section.
 // Intersect each sampled trajectory with that plane by its local straight tangent.
 // HDF5 transverse axes have no roll in this planar fixture; arbitrary 3D output
 // cannot be reconstructed from the currently unwritten TaitBryantAngles attribute.
 const section=q.slice(0,4).map(v=>new Float64Array(v));
 for(let i=0;i<common.n;i++){section[0][i]-=q[1][i]/q[5][i]*q[4][i];section[2][i]-=q[3][i]/q[5][i]*q[4][i];}
 const final=covariance(section);
 const ids=dataset(file,'id',true),charges=dataset(file,'q');
 const initialActions=initialCov?[0,2].map(i=>Math.sqrt(initialCov[i][i]*initialCov[i+1][i+1]-initialCov[i][i+1]**2)):null;
 const actions=[0,2].map(i=>Math.sqrt(final.cov[i][i]*final.cov[i+1][i+1]-final.cov[i][i+1]**2));
 const result={directory,current:matched.coasting_kv.current_A,ns:matched.coasting_kv.ns,phases:matched.mode_fractional_phases,periodicResidual:matched.diagnostics.periodic_residual,iterations:matched.coasting_kv.outer_iterations,n:common.n,uniqueIds:new Set(ids).size,charge:charges.reduce((s,v)=>s+v,0),initialActions,initialCov,finalCov:final.cov,finalActions:actions,initialError:initialCov?distance(initialCov,matched.covariance):null,finalError:distance(final.cov,matched.covariance),momentClosure:initialCov?distance(final.cov,initialCov):null,completed:/completed directed turn 1/.test(log),lossMessages:(log.match(/Deleted \d+ particles/g)||[]).length,commonMean:common.mean,commonCov:common.cov};
 fs.writeFileSync(path.join(directory,'analysis.json'),JSON.stringify(result,null,2)+'\n');
 return result;
}
if(process.argv[1]===new URL(import.meta.url).pathname) {const r=analyze(process.argv[2],process.argv[3]??'1000a',process.argv[4]??'run.log');console.log(JSON.stringify(r));}
