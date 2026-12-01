import fs from 'node:fs';
const v=fs.readFileSync('known-refined-search.csv','utf8').trim().split('\n').slice(1).map(l=>l.split(',').map(Number));console.log(v.slice(0,4).map(r=>({r:r[0],pr:r[1],status:r[4],eval:r[5],final_r:r[6],final_pr:r[7],traces:r.slice(14,16)})));
