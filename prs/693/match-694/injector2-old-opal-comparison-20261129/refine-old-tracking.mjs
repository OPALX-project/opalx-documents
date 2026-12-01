import fs from 'node:fs';import cp from 'node:child_process';
for(let j=0;j<4;j++)for(const sign of ['minus','plus']){
 const source=`runs/old-track-${j}-${sign}`,dir=`${source}-dt-quarter`;fs.mkdirSync(dir,{recursive:true});fs.copyFileSync(`${source}/bunch.dat`,`${dir}/bunch.dat`);
 fs.writeFileSync(`${dir}/compare.in`,fs.readFileSync(`${source}/compare.in`,'utf8').replace('MAXSTEPS=22000, STEPSPERTURN=20000','MAXSTEPS=88000, STEPSPERTURN=80000'));
 const a=cp.spawnSync('/Users/adelmann/OPAL-2022.1/bin/opal',['compare.in'],{cwd:dir,env:{...process.env,OPAL_PREFIX:'/Users/adelmann/OPAL-2022.1',OMP_NUM_THREADS:'1'},encoding:'utf8'});fs.writeFileSync(`${dir}/run.log`,a.stdout+a.stderr);console.log(dir,a.status);if(a.status!==0)process.exit(a.status||1);
}
