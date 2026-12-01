import fs from 'node:fs';import cp from 'node:child_process';
const template=fs.readFileSync('runs/old-native-4320/compare.in','utf8');const results=[];
for(const r of [325,330,335,337,337.54334095,340,345,355,360,370,380]){
 const dir=`runs/old-rguess-${r}`;fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(`${dir}/compare.in`,template.replace('RGUESS=300',`RGUESS=${r}`));
 const a=cp.spawnSync('/Users/adelmann/OPAL-2022.1/bin/opal',['compare.in'],{cwd:dir,env:{...process.env,OPAL_PREFIX:'/Users/adelmann/OPAL-2022.1',OMP_NUM_THREADS:'1'},encoding:'utf8'});let log=a.stdout+a.stderr;fs.writeFileSync(`${dir}/run.log`,log);let lines=log.split('\n').filter(s=>/converg|initial radius|initial momentum|tune:/.test(s));console.log(r,lines.join('\n'));results.push({r,status:a.status,summary:lines});
}fs.writeFileSync('native-old-scan.json',JSON.stringify(results,null,2)+'\n');
