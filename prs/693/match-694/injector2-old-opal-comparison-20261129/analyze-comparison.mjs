import fs from 'node:fs';
const root=process.cwd();
const newOrbit=JSON.parse(fs.readFileSync('runs/opalx-np1/cof.json','utf8')).orbits[0];
const csv=path=>fs.readFileSync(path,'utf8').trim().split('\n').map(l=>l.split(',').map(Number));
const legacy=csv('old-optics.csv').slice(1);
function eig(m){let tr=m[0]+m[3],det=m[0]*m[3]-m[1]*m[2],disc=tr*tr-4*det;return {trace:tr,determinant:det,eigenvalues:disc>=0?[(tr-Math.sqrt(disc))/2,(tr+Math.sqrt(disc))/2]:[{real:tr/2,imag:-Math.sqrt(-disc)/2},{real:tr/2,imag:Math.sqrt(-disc)/2}]};}
function cross(path,id){const rows=fs.readFileSync(path,'utf8').trim().split('\n').filter(l=>l.startsWith(`ID${id} `)).map(l=>l.trim().split(/\s+/).slice(1).map(Number));let prev=0,offset=0,angles=[];for(let i=0;i<rows.length;i++){let th=Math.atan2(rows[i][2],rows[i][0]);if(i>0&&th-prev<-Math.PI)offset+=2*Math.PI;angles.push(th+offset);prev=th;}
 const target=Math.PI/6+2*Math.PI;let ix=angles.findIndex(a=>a>=target);if(ix<2||ix+1>=rows.length)throw Error(`No supported return: ${path}`);
 let v=Array(6).fill(0);for(let i=ix-2;i<=ix+1;i++){let w=1;for(let j=ix-2;j<=ix+1;j++)if(j!==i)w*=(target-angles[j])/(angles[i]-angles[j]);for(let j=0;j<6;j++)v[j]+=w*rows[i][j];}
 const cs=Math.cos(Math.PI/6),sn=Math.sin(Math.PI/6);return {samples:rows.length,initial:rows[0],return_cartesian:v,coordinates:[v[0]*cs+v[2]*sn,v[1]*cs+v[3]*sn,-v[4],-v[5]],index:ix};
}
const native=[];
for(const suffix of ['', '-dt-half', '-dt-quarter']){let M=Array.from({length:4},()=>Array(4).fill(0)),returns=[];for(let j=0;j<4;j++){let eps=j%2===0?1e-5:1e-6;const prefix=`runs/old-track-${j}-`;
 let plus=cross(`${prefix}plus${suffix}/compare-trackOrbit.dat`,1),minus=cross(`${prefix}minus${suffix}/compare-trackOrbit.dat`,1);for(let i=0;i<4;i++)M[i][j]=(plus.coordinates[i]-minus.coordinates[i])/(2*eps)*(j>=2?-1:1);returns.push({column:j,plus,minus});
 }let block=j=>[M[j][j],M[j][j+1],M[j+1][j],M[j+1][j+1]];
 let reference=cross(`runs/old-track-0-minus${suffix}/compare-trackOrbit.dat`,0);
 native.push({steps_per_design_turn:suffix==='-dt-quarter'?80000:suffix?40000:20000,matrix:M,radial:eig(block(0)),vertical:eig(block(2)),reference_return:reference,perturbed_returns:returns});}
const r=legacy.at(-1),M=newOrbit.optics.one_turn_matrix;
const summary={settings:{legacy_version:'2022.1.0',legacy_revision:'a4e0e14466557289b4f7a843fb9eb72700ff1992',opalx_revision:'e7d1fe5d452c5335e8b514a463ac9b6beb00acc8',mass_GeV:.93827208816,kinetic_energy_MeV:.87,symmetry:1,sectors_averaged:1,rf:false,space_charge:false,section_deg:30},field_comparison:JSON.parse(fs.readFileSync('field-comparison.json')),gradient_comparison:JSON.parse(fs.readFileSync('gradient-comparison.json')),opalx:{r30_m:.392+newOrbit.solution.section_coordinates[0],pr30_mc:newOrbit.solution.section_coordinates[1],matrix:M,radial:eig([M[0][0],M[0][1],M[1][0],M[1][1]]),vertical:eig([M[2][2],M[2][3],M[3][2],M[3][3]])},legacy_equation_reconstruction:{label:'RK4 reconstruction of Gordon ODEs using unmodified libOPAL.a field queries; not a native OPAL monodromy dump',steps:r[0],r30_m:r[1],pr30_mc:r[2],difference_to_opalx_r_m:r[1]-(.392+newOrbit.solution.section_coordinates[0]),difference_to_opalx_pr_mc:r[2]-newOrbit.solution.section_coordinates[1],radial:eig(r.slice(5,9)),vertical:eig(r.slice(13,17)),reported_tune_reconstruction:[1-Math.acosh(Math.abs((r[5]+r[8])/2))/(2*Math.PI),1-Math.acosh(Math.abs((r[13]+r[16])/2))/(2*Math.PI)]},native_tracking:native};
fs.writeFileSync('comparison.json',JSON.stringify(summary,null,2)+'\n');
console.log(JSON.stringify({...summary,native_tracking:native.map(({perturbed_returns,...r})=>r)},null,2));
