import fs from 'node:fs';import cp from 'node:child_process';
for(let j=0;j<4;j++)for(const sign of ['minus','plus'])for(const n of [20000,40000]){
 const source=`runs/old-track-${j}-${sign}`,dir=n===20000?source:`${source}-dt-half`;
 if(n!==20000){fs.mkdirSync(dir,{recursive:true});fs.copyFileSync(`${source}/bunch.dat`,`${dir}/bunch.dat`);fs.copyFileSync(`${source}/compare.in`,`${dir}/compare.in`);}
 let text=fs.readFileSync(`${dir}/compare.in`,'utf8').replace('ENABLEHDF5=FALSE,\n','ENABLEHDF5=FALSE, ASCIIDUMP=TRUE,\n').replace('MAXSTEPS=22000, STEPSPERTURN=20000',`MAXSTEPS=${1.1*n}, STEPSPERTURN=${n}`);fs.writeFileSync(`${dir}/compare.in`,text);
 const a=cp.spawnSync('/Users/adelmann/OPAL-2022.1/bin/opal',['compare.in'],{cwd:dir,env:{...process.env,OPAL_PREFIX:'/Users/adelmann/OPAL-2022.1',OMP_NUM_THREADS:'1'},encoding:'utf8'});fs.writeFileSync(`${dir}/run.log`,a.stdout+a.stderr);console.log(dir,a.status);
 if(a.status!==0)process.exit(a.status||1);
}
